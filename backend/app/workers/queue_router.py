from app.core.constants import (
    AUDIO_VIDEO_EXTENSIONS,
    AUDIO_VIDEO_QUEUE,
    DOCUMENT_EXTENSIONS,
    DOCUMENT_QUEUE,
    VISION_EXTENSIONS,
    VISION_QUEUE,
)


def route_file_to_queue(file_type: str) -> str:
    ext = file_type.lower().lstrip(".")
    if ext in DOCUMENT_EXTENSIONS:
        return DOCUMENT_QUEUE
    if ext in VISION_EXTENSIONS:
        return VISION_QUEUE
    if ext in AUDIO_VIDEO_EXTENSIONS:
        return AUDIO_VIDEO_QUEUE
    return DOCUMENT_QUEUE
