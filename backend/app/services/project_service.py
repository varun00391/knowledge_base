import uuid

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.logging.setup import get_logger
from app.db.repositories.collection_repository import CollectionRepository
from app.db.repositories.file_repository import FileRepository
from app.db.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreateRequest, ProjectDetailResponse, ProjectStatsResponse

logger = get_logger(__name__)


class ProjectService:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._project_repo = ProjectRepository(db)
        self._collection_repo = CollectionRepository(db)
        self._file_repo = FileRepository(db)

    async def create_project(self, payload: ProjectCreateRequest) -> dict:
        project_id = str(uuid.uuid4())
        collection_id = str(uuid.uuid4())

        project = await self._project_repo.create(
            {
                "project_id": project_id,
                "name": payload.name.strip(),
                "description": payload.description.strip(),
            }
        )
        await self._collection_repo.create(
            {
                "collection_id": collection_id,
                "project_id": project_id,
            }
        )
        logger.info("Created project %s with collection %s", project_id, collection_id)
        return project

    async def list_projects(self, search: str | None = None) -> list[dict]:
        return await self._project_repo.list_all(search=search)

    async def get_project_detail(self, project_id: str) -> ProjectDetailResponse:
        project = await self._project_repo.get_by_id(project_id)
        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project {project_id} not found",
            )
        stats_data = await self._file_repo.get_project_stats(project_id)
        stats = ProjectStatsResponse(**stats_data)
        return ProjectDetailResponse(**project, stats=stats)

    async def get_collection_for_project(self, project_id: str) -> dict:
        collection = await self._collection_repo.get_by_project_id(project_id)
        if collection is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection for project {project_id} not found",
            )
        return collection
