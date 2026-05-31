from fastapi import APIRouter, Depends, File, UploadFile
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.api.dependencies.db import get_db
from app.schemas.file import FileResponse, FileUploadResponse, ProcessFilesResponse
from app.services.file_service import FileService

router = APIRouter(prefix="/api/v1/projects/{project_id}/files", tags=["files"])


@router.post("", response_model=FileUploadResponse, status_code=201)
async def upload_files(
    project_id: str,
    files: list[UploadFile] = File(...),
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> FileUploadResponse:
    service = FileService(db)
    uploaded, failed = await service.upload_files(project_id, files)
    return FileUploadResponse(
        uploaded=[FileResponse(**file_doc) for file_doc in uploaded],
        failed=failed,
    )


@router.get("", response_model=list[FileResponse])
async def list_files(
    project_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> list[FileResponse]:
    service = FileService(db)
    files = await service.list_files(project_id)
    return [FileResponse(**file_doc) for file_doc in files]


@router.post("/process", response_model=ProcessFilesResponse)
async def process_files(
    project_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> ProcessFilesResponse:
    service = FileService(db)
    result = await service.process_files(project_id)
    return ProcessFilesResponse(**result)
