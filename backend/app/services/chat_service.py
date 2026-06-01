from typing import Any

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.repositories.chat_repository import ChatRepository
from app.db.repositories.project_repository import ProjectRepository


class ChatService:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._chat_repo = ChatRepository(db)
        self._project_repo = ProjectRepository(db)

    async def _ensure_project(self, project_id: str) -> None:
        project = await self._project_repo.get_by_id(project_id)
        if project is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    async def list_messages(self, project_id: str) -> list[dict[str, Any]]:
        await self._ensure_project(project_id)
        return await self._chat_repo.list_by_project_id(project_id)

    async def save_message(
        self,
        project_id: str,
        role: str,
        content: str,
        *,
        sources: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        await self._ensure_project(project_id)
        return await self._chat_repo.insert(
            project_id,
            role,
            content,
            sources=sources,
        )

    async def save_exchange(
        self,
        project_id: str,
        user_content: str,
        assistant_content: str,
        *,
        sources: list[dict[str, Any]] | None = None,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        user_msg = await self.save_message(project_id, "user", user_content)
        assistant_msg = await self.save_message(
            project_id,
            "assistant",
            assistant_content,
            sources=sources,
        )
        return user_msg, assistant_msg
