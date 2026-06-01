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
    await db.document_metadata.create_indexes(
        [
            IndexModel([("file_id", ASCENDING)], unique=True),
            IndexModel([("project_id", ASCENDING)]),
        ]
    )
    await db.document_structure.create_indexes(
        [
            IndexModel([("file_id", ASCENDING)], unique=True),
            IndexModel([("project_id", ASCENDING)]),
        ]
    )
    await db.chunks.create_indexes(
        [
            IndexModel([("chunk_id", ASCENDING)], unique=True),
            IndexModel([("file_id", ASCENDING)]),
            IndexModel([("project_id", ASCENDING)]),
            IndexModel([("section_id", ASCENDING)]),
        ]
    )
    await db.relationships.create_indexes(
        [
            IndexModel([("parent_id", ASCENDING)]),
            IndexModel([("child_id", ASCENDING)]),
            IndexModel([("parent_type", ASCENDING), ("child_type", ASCENDING)]),
            IndexModel([("project_id", ASCENDING)]),
        ]
    )
    await db.chat_messages.create_indexes(
        [
            IndexModel([("message_id", ASCENDING)], unique=True),
            IndexModel([("project_id", ASCENDING), ("created_at", ASCENDING)]),
        ]
    )


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def serialize_doc(doc: dict[str, Any] | None) -> dict[str, Any] | None:
    if doc is None:
        return None
    doc.pop("_id", None)
    return doc
