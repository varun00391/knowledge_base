from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.indexes import serialize_doc, utc_now


class CollectionRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.collections

    async def create(self, collection: dict[str, Any]) -> dict[str, Any]:
        collection.setdefault("created_at", utc_now())
        await self._collection.insert_one(collection)
        return collection

    async def get_by_project_id(self, project_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"project_id": project_id})
        return serialize_doc(doc)

    async def delete_by_project_id(self, project_id: str) -> bool:
        result = await self._collection.delete_one({"project_id": project_id})
        return result.deleted_count > 0
