from enum import Enum


class FileStatus(str, Enum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    EXTRACTING = "extracting"
    NORMALIZING = "normalizing"
    COMPLETED = "completed"
    FAILED = "failed"


DOCUMENT_EXTENSIONS = {"pdf", "docx", "pptx", "xlsx", "txt", "md", "markdown"}
VISION_EXTENSIONS = {"jpg", "jpeg", "png", "tiff", "webp"}
AUDIO_VIDEO_EXTENSIONS = {"mp3", "wav", "mp4", "mov", "mkv", "m4a"}

PHASE1_UPLOAD_EXTENSIONS = DOCUMENT_EXTENSIONS | VISION_EXTENSIONS | AUDIO_VIDEO_EXTENSIONS

DOCUMENT_QUEUE = "document_queue"
VISION_QUEUE = "vision_queue"
AUDIO_VIDEO_QUEUE = "audio_video_queue"
