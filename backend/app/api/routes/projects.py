from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.api.dependencies.db import get_db
from app.schemas.project import ProjectCreateRequest, ProjectDetailResponse, ProjectResponse
from app.services.project_service import ProjectService

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=201)
async def create_project(
    payload: ProjectCreateRequest,
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> ProjectResponse:
    service = ProjectService(db)
    project = await service.create_project(payload)
    return ProjectResponse(**project)


@router.get("", response_model=list[ProjectResponse])
async def list_projects(
    search: str | None = Query(default=None),
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> list[ProjectResponse]:
    service = ProjectService(db)
    projects = await service.list_projects(search=search)
    return [ProjectResponse(**project) for project in projects]


@router.get("/{project_id}", response_model=ProjectDetailResponse)
async def get_project(
    project_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> ProjectDetailResponse:
    service = ProjectService(db)
    return await service.get_project_detail(project_id)
