from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.indexes import serialize_doc, utc_now


class ExtractedContentRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.extracted_content

    async def create(self, content_doc: dict[str, Any]) -> dict[str, Any]:
        content_doc.setdefault("created_at", utc_now())
        await self._collection.insert_one(content_doc)
        return content_doc

    async def get_by_file_id(self, file_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"file_id": file_id})
        return serialize_doc(doc)

    async def get_by_source_hash(self, source_file_hash: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"source_file_hash": source_file_hash})
        return serialize_doc(doc)

    async def delete_by_file_ids(self, file_ids: list[str]) -> int:
        if not file_ids:
            return 0
        result = await self._collection.delete_many({"file_id": {"$in": file_ids}})
        return result.deleted_count

    async def delete_by_project_file_ids(self, file_ids: list[str]) -> int:
        return await self.delete_by_file_ids(file_ids)
