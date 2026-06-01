from enum import Enum


class FileStatus(str, Enum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    EXTRACTING = "extracting"
    NORMALIZING = "normalizing"
    METADATA_EXTRACTING = "metadata_extracting"
    STRUCTURE_EXTRACTING = "structure_extracting"
    CHUNKING = "chunking"
    ENRICHING = "enriching"
    INDEXING = "indexing"
    COMPLETED = "completed"
    FAILED = "failed"


DOCUMENT_EXTENSIONS = {"pdf", "docx", "doc", "pptx", "xlsx", "txt", "md", "markdown"}
VISION_EXTENSIONS = {"jpg", "jpeg", "png", "tiff", "webp"}
AUDIO_EXTENSIONS = {"mp3", "wav", "aac", "m4a"}
VIDEO_EXTENSIONS = {"mp4", "mov", "mkv", "avi"}
AUDIO_VIDEO_EXTENSIONS = AUDIO_EXTENSIONS | VIDEO_EXTENSIONS

PHASE1_UPLOAD_EXTENSIONS = DOCUMENT_EXTENSIONS | VISION_EXTENSIONS | AUDIO_VIDEO_EXTENSIONS

DOCUMENT_QUEUE = "document_queue"
VISION_QUEUE = "vision_queue"
AUDIO_QUEUE = "audio_queue"
VIDEO_QUEUE = "video_queue"
AUDIO_VIDEO_QUEUE = "audio_video_queue"
INDEXING_QUEUE = "indexing_queue"

CHUNK_SIZE_TOKENS = 800
CHUNK_OVERLAP_TOKENS = 100
