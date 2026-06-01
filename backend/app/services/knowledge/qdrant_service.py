"""Qdrant vector database integration for embedding storage and indexing."""

from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http.models import (
    Distance,
    PointStruct,
    VectorParams,
    PayloadSchemaType,
)

from app.core.config.settings import settings
from app.core.logging.setup import get_logger

logger = get_logger(__name__)

_client: QdrantClient | None = None


def get_qdrant_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
    return _client


def ensure_collection() -> None:
    client = get_qdrant_client()
    collection_name = settings.qdrant_collection

    collections = client.get_collections().collections
    if any(c.name == collection_name for c in collections):
        logger.info("Qdrant collection '%s' already exists", collection_name)
        return

    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=settings.qdrant_vector_size,
            distance=Distance.COSINE,
        ),
    )

    client.create_payload_index(
        collection_name=collection_name,
        field_name="project_id",
        field_schema=PayloadSchemaType.KEYWORD,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="file_id",
        field_schema=PayloadSchemaType.KEYWORD,
    )
    logger.info("Created Qdrant collection '%s' (dim=%d)", collection_name, settings.qdrant_vector_size)


def upsert_vectors(chunks: list[dict[str, Any]]) -> int:
    client = get_qdrant_client()
    collection_name = settings.qdrant_collection

    points: list[PointStruct] = []
    for chunk in chunks:
        embedding = chunk.get("embedding")
        if embedding is None:
            continue

        payload: dict[str, Any] = {
            "chunk_id": chunk["chunk_id"],
            "file_id": chunk["file_id"],
            "project_id": chunk["project_id"],
            "section_id": chunk.get("section_id", ""),
            "content": chunk["content"],
            "heading": chunk.get("heading", ""),
            "page_number": chunk.get("page_number"),
            "chunk_index": chunk.get("chunk_index", 0),
        }

        metadata = chunk.get("metadata", {})
        if metadata:
            doc_meta = metadata.get("document", {})
            payload["file_name"] = doc_meta.get("file_name", "")
            payload["file_type"] = doc_meta.get("file_type", "")
            section_meta = metadata.get("section", {})
            payload["section_name"] = section_meta.get("section_name", "")

        points.append(PointStruct(
            id=chunk["chunk_id"],
            vector=embedding,
            payload=payload,
        ))

    if not points:
        return 0

    batch_size = 100
    total = 0
    for i in range(0, len(points), batch_size):
        batch = points[i : i + batch_size]
        client.upsert(collection_name=collection_name, points=batch)
        total += len(batch)

    logger.info("Upserted %d vectors to Qdrant collection '%s'", total, collection_name)
    return total


def delete_by_file_id(file_id: str) -> None:
    from qdrant_client.http.models import Filter, FieldCondition, MatchValue

    client = get_qdrant_client()
    client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=Filter(
            must=[FieldCondition(key="file_id", match=MatchValue(value=file_id))]
        ),
    )
    logger.info("Deleted vectors for file_id=%s from Qdrant", file_id)


def search_vectors(
    query_vector: list[float],
    project_id: str,
    *,
    limit: int = 20,
    file_ids: list[str] | None = None,
    file_types: list[str] | None = None,
) -> list[dict[str, Any]]:
    from qdrant_client.http.models import Filter, FieldCondition, MatchAny, MatchValue

    client = get_qdrant_client()
    must: list[Any] = [
        FieldCondition(key="project_id", match=MatchValue(value=project_id)),
    ]
    if file_ids:
        must.append(FieldCondition(key="file_id", match=MatchAny(any=file_ids)))
    if file_types:
        must.append(FieldCondition(key="file_type", match=MatchAny(any=file_types)))

    results = client.search(
        collection_name=settings.qdrant_collection,
        query_vector=query_vector,
        query_filter=Filter(must=must) if must else None,
        limit=limit,
        with_payload=True,
    )

    hits: list[dict[str, Any]] = []
    for point in results:
        payload = point.payload or {}
        hits.append({
            "chunk_id": payload.get("chunk_id", str(point.id)),
            "file_id": payload.get("file_id", ""),
            "project_id": payload.get("project_id", project_id),
            "content": payload.get("content", ""),
            "heading": payload.get("heading", ""),
            "page_number": payload.get("page_number"),
            "file_name": payload.get("file_name", ""),
            "file_type": payload.get("file_type", ""),
            "section_name": payload.get("section_name", ""),
            "section_id": payload.get("section_id", ""),
            "score": point.score or 0.0,
        })
    return hits


def delete_by_project_id(project_id: str) -> None:
    from qdrant_client.http.models import Filter, FieldCondition, MatchValue

    client = get_qdrant_client()
    client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=Filter(
            must=[FieldCondition(key="project_id", match=MatchValue(value=project_id))]
        ),
    )
    logger.info("Deleted vectors for project_id=%s from Qdrant", project_id)
