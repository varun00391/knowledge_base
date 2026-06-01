from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.indexes import serialize_doc, utc_now


class RelationshipRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.relationships

    async def insert_many(self, relationships: list[dict[str, Any]]) -> int:
        if not relationships:
            return 0
        now = utc_now()
        for rel in relationships:
            rel.setdefault("created_at", now)
        result = await self._collection.insert_many(relationships)
        return len(result.inserted_ids)

    async def get_children(
        self, parent_id: str, parent_type: str, child_type: str
    ) -> list[dict[str, Any]]:
        cursor = self._collection.find({
            "parent_id": parent_id,
            "parent_type": parent_type,
            "child_type": child_type,
        })
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def get_parent(
        self, child_id: str, child_type: str, parent_type: str
    ) -> dict[str, Any] | None:
        doc = await self._collection.find_one({
            "child_id": child_id,
            "child_type": child_type,
            "parent_type": parent_type,
        })
        return serialize_doc(doc)

    async def delete_by_project_id(self, project_id: str) -> int:
        result = await self._collection.delete_many({"project_id": project_id})
        return result.deleted_count

    async def delete_by_file_id(self, file_id: str) -> int:
        result = await self._collection.delete_many({
            "$or": [{"parent_id": file_id}, {"metadata.file_id": file_id}]
        })
        return result.deleted_count
