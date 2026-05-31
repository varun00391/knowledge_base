from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.indexes import serialize_doc, utc_now


class ProjectRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.projects

    async def create(self, project: dict[str, Any]) -> dict[str, Any]:
        project.setdefault("created_at", utc_now())
        await self._collection.insert_one(project)
        return project

    async def get_by_id(self, project_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"project_id": project_id})
        return serialize_doc(doc)

    async def list_all(self, search: str | None = None) -> list[dict[str, Any]]:
        query: dict[str, Any] = {}
        if search:
            query["name"] = {"$regex": search, "$options": "i"}
        cursor = self._collection.find(query).sort("created_at", -1)
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def delete(self, project_id: str) -> bool:
        result = await self._collection.delete_one({"project_id": project_id})
        return result.deleted_count > 0
