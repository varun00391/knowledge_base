from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.api.dependencies.db import get_db
from app.schemas.file import FileExtractedContentResponse
from app.services.file_service import FileService

router = APIRouter(prefix="/api/v1/files", tags=["files"])


@router.get("/{file_id}/content", response_model=FileExtractedContentResponse)
async def get_file_content(
    file_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> FileExtractedContentResponse:
    service = FileService(db)
    content = await service.get_file_content(file_id)
    return FileExtractedContentResponse(**content)
