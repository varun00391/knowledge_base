from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.indexes import serialize_doc, utc_now


class ChunkRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.chunks

    async def insert_many(self, chunks: list[dict[str, Any]]) -> int:
        if not chunks:
            return 0
        now = utc_now()
        for chunk in chunks:
            chunk.setdefault("created_at", now)
        result = await self._collection.insert_many(chunks)
        return len(result.inserted_ids)

    async def get_by_chunk_id(self, chunk_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"chunk_id": chunk_id})
        return serialize_doc(doc)

    async def get_by_chunk_ids(self, chunk_ids: list[str]) -> list[dict[str, Any]]:
        if not chunk_ids:
            return []
        cursor = self._collection.find({"chunk_id": {"$in": chunk_ids}})
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def list_by_file_id(self, file_id: str) -> list[dict[str, Any]]:
        cursor = self._collection.find({"file_id": file_id}).sort("chunk_index", 1)
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def list_by_project_id(self, project_id: str) -> list[dict[str, Any]]:
        cursor = self._collection.find({"project_id": project_id}).sort("created_at", 1)
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def delete_by_file_id(self, file_id: str) -> int:
        result = await self._collection.delete_many({"file_id": file_id})
        return result.deleted_count

    async def delete_by_file_ids(self, file_ids: list[str]) -> int:
        if not file_ids:
            return 0
        result = await self._collection.delete_many({"file_id": {"$in": file_ids}})
        return result.deleted_count

    async def count_by_file_id(self, file_id: str) -> int:
        return await self._collection.count_documents({"file_id": file_id})
