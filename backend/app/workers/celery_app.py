from celery import Celery

from app.core.config.settings import settings

celery_app = Celery(
    "knowledgeos",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.workers.tasks.document_tasks",
        "app.workers.tasks.vision_tasks",
        "app.workers.tasks.media_tasks",
        "app.workers.tasks.knowledge_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

celery_app.conf.task_routes = {
    "app.workers.tasks.document_tasks.process_document_file": {"queue": "document_queue"},
    "app.workers.tasks.vision_tasks.process_vision_file": {"queue": "vision_queue"},
    "app.workers.tasks.media_tasks.process_audio_video_file": {"queue": "audio_video_queue"},
    "app.workers.tasks.knowledge_tasks.run_knowledge_pipeline": {"queue": "document_queue"},
    "app.workers.tasks.knowledge_tasks.index_vectors": {"queue": "indexing_queue"},
    "app.workers.tasks.knowledge_tasks.index_bm25": {"queue": "bm25_queue"},
}
