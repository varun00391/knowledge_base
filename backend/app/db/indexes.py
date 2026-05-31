from datetime import datetime, timezone
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ASCENDING, IndexModel


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.projects.create_indexes(
        [
            IndexModel([("project_id", ASCENDING)], unique=True),
            IndexModel([("created_at", ASCENDING)]),
        ]
    )
    await db.collections.create_indexes(
        [
            IndexModel([("collection_id", ASCENDING)], unique=True),
            IndexModel([("project_id", ASCENDING)], unique=True),
        ]
    )
    await db.files.create_indexes(
        [
            IndexModel([("file_id", ASCENDING)], unique=True),
            IndexModel([("project_id", ASCENDING)]),
            IndexModel([("collection_id", ASCENDING)]),
            IndexModel([("file_hash", ASCENDING)]),
            IndexModel([("status", ASCENDING)]),
        ]
    )
    await db.extracted_content.create_indexes(
        [
            IndexModel([("file_id", ASCENDING)], unique=True),
            IndexModel([("source_file_hash", ASCENDING)]),
        ]
    )


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def serialize_doc(doc: dict[str, Any] | None) -> dict[str, Any] | None:
    if doc is None:
        return None
    doc.pop("_id", None)
    return doc
