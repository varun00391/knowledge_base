from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.indexes import serialize_doc, utc_now


class StructureRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.document_structure

    async def upsert(self, file_id: str, structure: dict[str, Any]) -> dict[str, Any]:
        structure["updated_at"] = utc_now()
        result = await self._collection.find_one_and_update(
            {"file_id": file_id},
            {"$set": structure, "$setOnInsert": {"created_at": utc_now()}},
            upsert=True,
            return_document=True,
        )
        return serialize_doc(result)

    async def get_by_file_id(self, file_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"file_id": file_id})
        return serialize_doc(doc)

    async def delete_by_file_ids(self, file_ids: list[str]) -> int:
        if not file_ids:
            return 0
        result = await self._collection.delete_many({"file_id": {"$in": file_ids}})
        return result.deleted_count
