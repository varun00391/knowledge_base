from datetime import datetime

from pydantic import BaseModel

from app.core.constants import FileStatus


class FileResponse(BaseModel):
    file_id: str
    project_id: str
    collection_id: str
    filename: str
    file_type: str
    file_size: int
    file_hash: str
    storage_path: str
    status: FileStatus
    created_at: datetime
    error_message: str | None = None


class FileUploadResponse(BaseModel):
    uploaded: list[FileResponse]
    failed: list[dict[str, str]]


class ProcessFilesResponse(BaseModel):
    queued: int
    reused: int
    skipped: int
    message: str


class FileExtractedContentResponse(BaseModel):
    file_id: str
    file_name: str
    status: FileStatus
    content: str
