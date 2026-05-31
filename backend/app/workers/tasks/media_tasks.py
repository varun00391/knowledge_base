from datetime import datetime, timezone

from app.core.constants import FileStatus
from app.core.logging.setup import get_logger
from app.workers.celery_app import celery_app
from app.workers.db import get_sync_database

logger = get_logger(__name__)

PHASE1_MESSAGE = "Audio/video processing is not implemented in Phase 1"


@celery_app.task(name="app.workers.tasks.media_tasks.process_audio_video_file")
def process_audio_video_file(file_id: str) -> dict:
    db = get_sync_database()
    db.files.update_one(
        {"file_id": file_id},
        {
            "$set": {
                "status": FileStatus.FAILED,
                "error_message": PHASE1_MESSAGE,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    logger.info("Audio/video queue stub handled file %s", file_id)
    return {"file_id": file_id, "status": FileStatus.FAILED, "message": PHASE1_MESSAGE}
