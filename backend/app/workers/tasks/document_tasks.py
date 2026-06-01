import time
from datetime import datetime, timezone

from app.core.constants import FileStatus
from app.core.logging.setup import get_logger
from app.processing.pipeline import extract_content, normalize_content
from app.services.storage_service import StorageService
from app.workers.celery_app import celery_app
from app.workers.db import get_sync_database

logger = get_logger(__name__)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@celery_app.task(name="app.workers.tasks.document_tasks.process_document_file", bind=True, max_retries=3)
def process_document_file(self, file_id: str) -> dict:
    db = get_sync_database()
    files = db.files
    extracted = db.extracted_content
    storage = StorageService()

    file_doc = files.find_one({"file_id": file_id})
    if file_doc is None:
        logger.error("File %s not found for processing", file_id)
        return {"file_id": file_id, "status": "not_found"}

    start_time = time.perf_counter()
    try:
        files.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.EXTRACTING, "updated_at": _utc_now()}},
        )

        file_bytes = storage.download_file(file_doc["storage_path"])
        extraction = extract_content(
            file_bytes,
            file_doc["filename"],
            file_doc["file_type"],
        )

        files.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.NORMALIZING, "updated_at": _utc_now()}},
        )

        normalized = normalize_content(file_id, extraction)
        processing_time = round(time.perf_counter() - start_time, 2)
        metadata = {
            **extraction.metadata,
            "processing_time": processing_time,
        }

        extracted.update_one(
            {"file_id": file_id},
            {
                "$set": {
                    "file_id": file_id,
                    "source_file_hash": file_doc["file_hash"],
                    "normalized_content": normalized,
                    "extraction_metadata": metadata,
                    "updated_at": _utc_now(),
                },
                "$setOnInsert": {"created_at": _utc_now()},
            },
            upsert=True,
        )

        logger.info("Extraction + normalization completed for %s in %ss", file_id, processing_time)

        from app.workers.tasks.knowledge_tasks import run_knowledge_pipeline
        run_knowledge_pipeline.apply_async(kwargs={"file_id": file_id}, queue="document_queue")
        logger.info("Dispatched knowledge pipeline for file %s", file_id)

        return {"file_id": file_id, "status": "knowledge_pipeline_dispatched"}

    except Exception as exc:
        logger.exception("Failed to process document file %s", file_id)
        files.update_one(
            {"file_id": file_id},
            {
                "$set": {
                    "status": FileStatus.FAILED,
                    "error_message": str(exc),
                    "updated_at": _utc_now(),
                }
            },
        )
        raise self.retry(exc=exc, countdown=2 ** self.request.retries) from exc
