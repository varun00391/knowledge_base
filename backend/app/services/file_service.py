import mimetypes
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.constants import PHASE1_UPLOAD_EXTENSIONS, FileStatus
from app.core.logging.setup import get_logger
from app.db.repositories.extracted_content_repository import ExtractedContentRepository
from app.db.repositories.file_repository import FileRepository
from app.services.project_service import ProjectService
from app.services.storage_service import StorageService
from app.utils.content_merger import merge_normalized_content
from app.workers.queue_router import route_file_to_queue
from app.workers.tasks.document_tasks import process_document_file
from app.workers.tasks.media_tasks import process_audio_video_file
from app.workers.tasks.vision_tasks import process_vision_file

logger = get_logger(__name__)


class FileService:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._file_repo = FileRepository(db)
        self._content_repo = ExtractedContentRepository(db)
        self._project_service = ProjectService(db)
        self._storage = StorageService()

    @staticmethod
    def _get_extension(filename: str) -> str:
        return Path(filename).suffix.lstrip(".").lower()

    @staticmethod
    def _validate_extension(filename: str) -> str:
        ext = FileService._get_extension(filename)
        if ext not in PHASE1_UPLOAD_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: .{ext or 'unknown'}",
            )
        return ext

    async def upload_files(
        self,
        project_id: str,
        files: list[UploadFile],
    ) -> tuple[list[dict], list[dict[str, str]]]:
        project = await self._project_service.get_project_detail(project_id)
        collection = await self._project_service.get_collection_for_project(project_id)

        uploaded: list[dict] = []
        failed: list[dict[str, str]] = []

        for upload in files:
            if not upload.filename:
                failed.append({"filename": "unknown", "error": "Missing filename"})
                continue
            try:
                ext = self._validate_extension(upload.filename)
                content = await upload.read()
                if not content:
                    failed.append({"filename": upload.filename, "error": "Empty file"})
                    continue

                file_io = StorageService.bytes_io(content)
                file_hash = self._storage.compute_sha256(file_io)
                file_id = str(uuid.uuid4())
                storage_path = self._storage.build_object_path(
                    project_id, file_id, upload.filename
                )
                content_type = upload.content_type or mimetypes.guess_type(upload.filename)[0] or "application/octet-stream"

                self._storage.upload_file(
                    file_io,
                    storage_path,
                    content_type,
                    len(content),
                )

                file_doc = await self._file_repo.create(
                    {
                        "file_id": file_id,
                        "project_id": project.project_id,
                        "collection_id": collection["collection_id"],
                        "filename": upload.filename,
                        "file_type": ext,
                        "file_size": len(content),
                        "file_hash": file_hash,
                        "storage_path": storage_path,
                        "status": FileStatus.UPLOADED,
                    }
                )
                uploaded.append(file_doc)
                logger.info("Uploaded file %s to project %s", file_id, project_id)
            except HTTPException:
                raise
            except Exception as exc:
                logger.exception("Failed to upload file %s", upload.filename)
                failed.append({"filename": upload.filename, "error": str(exc)})

        return uploaded, failed

    async def list_files(self, project_id: str) -> list[dict]:
        await self._project_service.get_project_detail(project_id)
        return await self._file_repo.list_by_project(project_id)

    async def process_files(self, project_id: str) -> dict:
        await self._project_service.get_project_detail(project_id)
        files = await self._file_repo.list_uploaded_by_project(project_id)

        queued = 0
        reused = 0
        skipped = 0

        for file_doc in files:
            if file_doc["status"] not in (FileStatus.UPLOADED, FileStatus.FAILED):
                skipped += 1
                continue

            existing = await self._file_repo.find_completed_by_hash(file_doc["file_hash"])
            if existing and existing["file_id"] != file_doc["file_id"]:
                await self._reuse_existing_extraction(file_doc, existing)
                reused += 1
                continue

            queue_name = route_file_to_queue(file_doc["file_type"])
            await self._file_repo.update_status(file_doc["file_id"], FileStatus.QUEUED)

            task_kwargs = {"file_id": file_doc["file_id"]}
            if queue_name == "document_queue":
                process_document_file.apply_async(kwargs=task_kwargs, queue=queue_name)
            elif queue_name == "vision_queue":
                process_vision_file.apply_async(kwargs=task_kwargs, queue=queue_name)
            else:
                process_audio_video_file.apply_async(kwargs=task_kwargs, queue=queue_name)
            queued += 1

        message = f"Processing started: {queued} queued, {reused} reused, {skipped} skipped"
        logger.info("Process files for project %s: %s", project_id, message)
        return {
            "queued": queued,
            "reused": reused,
            "skipped": skipped,
            "message": message,
        }

    async def _reuse_existing_extraction(self, file_doc: dict, existing: dict) -> None:
        existing_content = await self._content_repo.get_by_file_id(existing["file_id"])
        if existing_content is None:
            existing_content = await self._content_repo.get_by_source_hash(
                file_doc["file_hash"]
            )

        if existing_content is None:
            await self._file_repo.update_status(
                file_doc["file_id"],
                FileStatus.FAILED,
                error_message="Duplicate hash found but no extraction data available",
            )
            return

        await self._content_repo.create(
            {
                "file_id": file_doc["file_id"],
                "source_file_hash": file_doc["file_hash"],
                "normalized_content": existing_content["normalized_content"],
                "extraction_metadata": {
                    **existing_content.get("extraction_metadata", {}),
                    "reused_from_file_id": existing["file_id"],
                },
            }
        )
        await self._file_repo.update_status(file_doc["file_id"], FileStatus.COMPLETED)
        logger.info(
            "Reused extraction for file %s from %s",
            file_doc["file_id"],
            existing["file_id"],
        )

    async def get_file_content(self, file_id: str) -> dict:
        file_doc = await self._file_repo.get_by_id(file_id)
        if file_doc is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"File {file_id} not found",
            )

        if file_doc["status"] != FileStatus.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Extraction is not completed. Current status: {file_doc['status']}",
            )

        extracted = await self._content_repo.get_by_file_id(file_id)
        if extracted is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Extracted content is not available for this file",
            )

        merged_content = merge_normalized_content(extracted.get("normalized_content"))
        if not merged_content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Extracted content is empty or unavailable",
            )

        return {
            "file_id": file_doc["file_id"],
            "file_name": file_doc["filename"],
            "status": file_doc["status"],
            "content": merged_content,
        }
