import time
from datetime import datetime, timezone

from app.core.constants import AUDIO_EXTENSIONS, VIDEO_EXTENSIONS, FileStatus
from app.core.logging.setup import get_logger
from app.processing.pipelines.audio_pipeline import normalize_audio_content, process_audio
from app.processing.pipelines.video_pipeline import normalize_video_content, process_video
from app.services.storage_service import StorageService
from app.workers.celery_app import celery_app
from app.workers.db import get_sync_database

logger = get_logger(__name__)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@celery_app.task(name="app.workers.tasks.media_tasks.process_audio_video_file", bind=True, max_retries=3)
def process_audio_video_file(self, file_id: str) -> dict:
    db = get_sync_database()
    files = db.files
    extracted = db.extracted_content
    storage = StorageService()

    file_doc = files.find_one({"file_id": file_id})
    if file_doc is None:
        logger.error("File %s not found for media processing", file_id)
        return {"file_id": file_id, "status": "not_found"}

    file_type = file_doc.get("file_type", "").lower()
    start_time = time.perf_counter()

    try:
        files.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.EXTRACTING, "updated_at": _utc_now()}},
        )

        file_bytes = storage.download_file(file_doc["storage_path"])

        if file_type in AUDIO_EXTENSIONS:
            extraction = process_audio(file_bytes, file_doc["filename"], file_type)
            normalized = normalize_audio_content(file_id, extraction)
        elif file_type in VIDEO_EXTENSIONS:
            extraction = process_video(file_bytes, file_doc["filename"], file_type)
            normalized = normalize_video_content(file_id, extraction)
        else:
            raise ValueError(f"Unsupported media type: {file_type}")

        files.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.NORMALIZING, "updated_at": _utc_now()}},
        )

        processing_time = round(time.perf_counter() - start_time, 2)
        metadata = {**extraction.metadata, "processing_time": processing_time}

        extracted.update_one(
            {"file_id": file_id},
            {
                "$set": {
                    "file_id": file_id,
                    "source_file_hash": file_doc.get("file_hash", ""),
                    "normalized_content": normalized,
                    "extraction_metadata": metadata,
                    "updated_at": _utc_now(),
                },
                "$setOnInsert": {"created_at": _utc_now()},
            },
            upsert=True,
        )

        logger.info("Media extraction + normalization completed for %s in %ss", file_id, processing_time)

        from app.workers.tasks.knowledge_tasks import run_knowledge_pipeline
        run_knowledge_pipeline.apply_async(kwargs={"file_id": file_id}, queue="audio_video_queue")

        return {"file_id": file_id, "status": "knowledge_pipeline_dispatched"}

    except Exception as exc:
        logger.exception("Failed to process media file %s", file_id)
        files.update_one(
            {"file_id": file_id},
            {"$set": {"status": FileStatus.FAILED, "error_message": str(exc), "updated_at": _utc_now()}},
        )
        raise self.retry(exc=exc, countdown=2 ** self.request.retries) from exc
