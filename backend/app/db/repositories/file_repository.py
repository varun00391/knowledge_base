from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.constants import FileStatus
from app.db.indexes import serialize_doc, utc_now


class FileRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.files

    async def create(self, file_doc: dict[str, Any]) -> dict[str, Any]:
        file_doc.setdefault("created_at", utc_now())
        file_doc.setdefault("status", FileStatus.UPLOADED)
        await self._collection.insert_one(file_doc)
        return file_doc

    async def get_by_id(self, file_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"file_id": file_id})
        return serialize_doc(doc)

    async def list_by_project(self, project_id: str) -> list[dict[str, Any]]:
        cursor = self._collection.find({"project_id": project_id}).sort("created_at", -1)
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def update_status(
        self,
        file_id: str,
        status: FileStatus,
        error_message: str | None = None,
    ) -> dict[str, Any] | None:
        update: dict[str, Any] = {"status": status, "updated_at": utc_now()}
        if error_message is not None:
            update["error_message"] = error_message
        result = await self._collection.find_one_and_update(
            {"file_id": file_id},
            {"$set": update},
            return_document=True,
        )
        return serialize_doc(result)

    async def find_completed_by_hash(self, file_hash: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one(
            {"file_hash": file_hash, "status": FileStatus.COMPLETED}
        )
        return serialize_doc(doc)

    async def list_uploaded_by_project(self, project_id: str) -> list[dict[str, Any]]:
        cursor = self._collection.find(
            {
                "project_id": project_id,
                "status": {"$in": [FileStatus.UPLOADED, FileStatus.FAILED]},
            }
        )
        return [serialize_doc(doc) async for doc in cursor if doc]

    async def get_project_stats(self, project_id: str) -> dict[str, Any]:
        pipeline = [
            {"$match": {"project_id": project_id}},
            {
                "$group": {
                    "_id": None,
                    "total_files": {"$sum": 1},
                    "total_size": {"$sum": "$file_size"},
                    "processed_files": {
                        "$sum": {
                            "$cond": [{"$eq": ["$status", FileStatus.COMPLETED]}, 1, 0]
                        }
                    },
                    "pending_files": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$in": [
                                        "$status",
                                        [
                                            FileStatus.UPLOADED,
                                            FileStatus.QUEUED,
                                            FileStatus.EXTRACTING,
                                            FileStatus.NORMALIZING,
                                            FileStatus.METADATA_EXTRACTING,
                                            FileStatus.STRUCTURE_EXTRACTING,
                                            FileStatus.CHUNKING,
                                            FileStatus.ENRICHING,
                                            FileStatus.INDEXING,
                                        ],
                                    ]
                                },
                                1,
                                0,
                            ]
                        }
                    },
                }
            },
        ]
        cursor = self._collection.aggregate(pipeline)
        results = await cursor.to_list(length=1)
        if not results:
            return {
                "total_files": 0,
                "total_size": 0,
                "processed_files": 0,
                "pending_files": 0,
            }
        stats = results[0]
        stats.pop("_id", None)
        return stats

    async def delete_by_project(self, project_id: str) -> int:
        result = await self._collection.delete_many({"project_id": project_id})
        return result.deleted_count
