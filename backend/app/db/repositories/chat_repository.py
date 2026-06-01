import uuid
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.indexes import serialize_doc, utc_now


class ChatRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.chat_messages

    async def insert(
        self,
        project_id: str,
        role: str,
        content: str,
        *,
        sources: list[dict[str, Any]] | None = None,
        message_id: str | None = None,
    ) -> dict[str, Any]:
        doc = {
            "message_id": message_id or str(uuid.uuid4()),
            "project_id": project_id,
            "role": role,
            "content": content,
            "sources": sources or [],
            "created_at": utc_now(),
        }
        await self._collection.insert_one(doc)
        return serialize_doc(doc)  # type: ignore[return-value]

    async def list_by_project_id(
        self,
        project_id: str,
        *,
        limit: int = 500,
    ) -> list[dict[str, Any]]:
        cursor = (
            self._collection.find({"project_id": project_id})
            .sort("created_at", 1)
            .limit(limit)
        )
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def delete_by_project_id(self, project_id: str) -> int:
        result = await self._collection.delete_many({"project_id": project_id})
        return result.deleted_count
