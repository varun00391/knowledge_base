"""Typesense BM25 keyword index integration for chunk storage and indexing."""

from typing import Any

import typesense

from app.core.config.settings import settings
from app.core.logging.setup import get_logger

logger = get_logger(__name__)

_client: typesense.Client | None = None


def get_typesense_client() -> typesense.Client:
    global _client
    if _client is None:
        _client = typesense.Client({
            "nodes": [{
                "host": settings.typesense_host,
                "port": str(settings.typesense_port),
                "protocol": "http",
            }],
            "api_key": settings.typesense_api_key,
            "connection_timeout_seconds": 10,
        })
    return _client


def ensure_collection() -> None:
    client = get_typesense_client()
    collection_name = settings.typesense_collection

    try:
        client.collections[collection_name].retrieve()
        logger.info("Typesense collection '%s' already exists", collection_name)
        return
    except typesense.exceptions.ObjectNotFound:
        pass

    schema = {
        "name": collection_name,
        "fields": [
            {"name": "chunk_id", "type": "string"},
            {"name": "file_id", "type": "string", "facet": True},
            {"name": "project_id", "type": "string", "facet": True},
            {"name": "section_id", "type": "string", "optional": True},
            {"name": "content", "type": "string"},
            {"name": "heading", "type": "string", "optional": True},
            {"name": "file_name", "type": "string", "optional": True, "facet": True},
            {"name": "file_type", "type": "string", "optional": True, "facet": True},
            {"name": "section_name", "type": "string", "optional": True},
            {"name": "page_number", "type": "int32", "optional": True},
            {"name": "chunk_index", "type": "int32"},
        ],
        "default_sorting_field": "chunk_index",
    }

    client.collections.create(schema)
    logger.info("Created Typesense collection '%s'", collection_name)


def index_chunks(chunks: list[dict[str, Any]]) -> int:
    client = get_typesense_client()
    collection_name = settings.typesense_collection

    documents: list[dict[str, Any]] = []
    for chunk in chunks:
        metadata = chunk.get("metadata", {})
        doc_meta = metadata.get("document", {})
        section_meta = metadata.get("section", {})

        doc = {
            "id": chunk["chunk_id"],
            "chunk_id": chunk["chunk_id"],
            "file_id": chunk["file_id"],
            "project_id": chunk["project_id"],
            "section_id": chunk.get("section_id", ""),
            "content": chunk["content"],
            "heading": chunk.get("heading", ""),
            "file_name": doc_meta.get("file_name", ""),
            "file_type": doc_meta.get("file_type", ""),
            "section_name": section_meta.get("section_name", ""),
            "page_number": chunk.get("page_number") or 0,
            "chunk_index": chunk.get("chunk_index", 0),
        }
        documents.append(doc)

    if not documents:
        return 0

    batch_size = 100
    total = 0
    for i in range(0, len(documents), batch_size):
        batch = documents[i : i + batch_size]
        results = client.collections[collection_name].documents.import_(batch, {"action": "upsert"})
        success = sum(1 for r in results if isinstance(r, dict) and r.get("success", True))
        total += success

    logger.info("Indexed %d chunks to Typesense collection '%s'", total, collection_name)
    return total


def search_bm25(
    query: str,
    project_id: str,
    *,
    limit: int = 20,
    file_ids: list[str] | None = None,
    file_types: list[str] | None = None,
) -> list[dict[str, Any]]:
    client = get_typesense_client()
    collection_name = settings.typesense_collection

    filters = [f"project_id:={project_id}"]
    if file_ids:
        ids_filter = ",".join(file_ids)
        filters.append(f"file_id:=[{ids_filter}]")
    if file_types:
        types_filter = ",".join(file_types)
        filters.append(f"file_type:=[{types_filter}]")

    search_params = {
        "q": query,
        "query_by": "content,heading,file_name,section_name",
        "filter_by": " && ".join(filters),
        "per_page": limit,
        "prefix": False,
    }

    try:
        result = client.collections[collection_name].documents.search(search_params)
    except Exception:
        logger.warning("Typesense search failed for project %s", project_id, exc_info=True)
        return []

    hits: list[dict[str, Any]] = []
    for doc in result.get("hits", []):
        item = doc.get("document", {})
        hits.append({
            "chunk_id": item.get("chunk_id", item.get("id", "")),
            "file_id": item.get("file_id", ""),
            "project_id": item.get("project_id", project_id),
            "content": item.get("content", ""),
            "heading": item.get("heading", ""),
            "page_number": item.get("page_number") or None,
            "file_name": item.get("file_name", ""),
            "file_type": item.get("file_type", ""),
            "section_name": item.get("section_name", ""),
            "section_id": item.get("section_id", ""),
            "score": doc.get("text_match", 0) / 1e9,
        })
    return hits


def delete_by_file_id(file_id: str) -> None:
    client = get_typesense_client()
    collection_name = settings.typesense_collection
    try:
        client.collections[collection_name].documents.delete(
            {"filter_by": f"file_id:={file_id}"}
        )
        logger.info("Deleted Typesense documents for file_id=%s", file_id)
    except Exception:
        logger.warning("Failed to delete Typesense documents for file_id=%s", file_id)


def delete_by_project_id(project_id: str) -> None:
    client = get_typesense_client()
    collection_name = settings.typesense_collection
    try:
        client.collections[collection_name].documents.delete(
            {"filter_by": f"project_id:={project_id}"}
        )
        logger.info("Deleted Typesense documents for project_id=%s", project_id)
    except Exception:
        logger.warning("Failed to delete Typesense documents for project_id=%s", project_id)
