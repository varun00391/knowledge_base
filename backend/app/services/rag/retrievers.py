"""Parallel retrieval: BM25, vector, parent, structure, and vision."""

import asyncio
import re
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.db.repositories.chunk_repository import ChunkRepository
from app.db.repositories.relationship_repository import RelationshipRepository
from app.db.repositories.structure_repository import StructureRepository
from app.services.knowledge.embedding_service import get_embedding_model
from app.services.knowledge import qdrant_service, typesense_service
from app.services.rag.models import MetadataFilters, RetrievedChunk

logger = get_logger(__name__)

_IMAGE_TYPES = {"png", "jpg", "jpeg", "webp", "tiff", "gif", "bmp"}


def _hit_to_chunk(hit: dict[str, Any], retriever: str) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=hit["chunk_id"],
        file_id=hit.get("file_id", ""),
        project_id=hit.get("project_id", ""),
        content=hit.get("content", ""),
        score=float(hit.get("score", 0)),
        retriever=retriever,
        heading=hit.get("heading", ""),
        page_number=hit.get("page_number"),
        file_name=hit.get("file_name", ""),
        file_type=hit.get("file_type", ""),
        section_name=hit.get("section_name", ""),
        section_id=hit.get("section_id", ""),
    )


def _doc_to_chunk(doc: dict[str, Any], retriever: str, score: float = 0.5) -> RetrievedChunk:
    metadata = doc.get("metadata", {})
    doc_meta = metadata.get("document", {})
    section_meta = metadata.get("section", {})
    return RetrievedChunk(
        chunk_id=doc["chunk_id"],
        file_id=doc.get("file_id", ""),
        project_id=doc.get("project_id", ""),
        content=doc.get("content", ""),
        score=score,
        retriever=retriever,
        heading=doc.get("heading", ""),
        page_number=doc.get("page_number") or section_meta.get("page_number"),
        file_name=doc_meta.get("file_name", ""),
        file_type=doc_meta.get("file_type", ""),
        section_name=section_meta.get("section_name", ""),
        section_id=doc.get("section_id", ""),
        metadata=metadata,
    )


async def parallel_retrieve(
    db: AsyncIOMotorDatabase,
    queries: list[str],
    filters: MetadataFilters,
    active_retrievers: list[str],
) -> dict[str, list[RetrievedChunk]]:
    limit = settings.rag_retrieval_limit
    primary_query = queries[0] if queries else ""

    tasks: dict[str, Any] = {}
    if "bm25" in active_retrievers:
        tasks["bm25"] = asyncio.to_thread(
            _retrieve_bm25, primary_query, filters, limit, queries
        )
    if "vector" in active_retrievers:
        tasks["vector"] = asyncio.to_thread(
            _retrieve_vector, primary_query, filters, limit
        )
    if "parent" in active_retrievers:
        tasks["parent"] = _retrieve_parent(db, primary_query, filters, limit)
    if "structure" in active_retrievers:
        tasks["structure"] = _retrieve_structure(db, primary_query, filters, limit)
    if "vision" in active_retrievers:
        tasks["vision"] = asyncio.to_thread(
            _retrieve_vision, primary_query, filters, limit
        )

    results: dict[str, list[RetrievedChunk]] = {}
    if not tasks:
        return results

    keys = list(tasks.keys())
    gathered = await asyncio.gather(*tasks.values(), return_exceptions=True)
    for key, result in zip(keys, gathered):
        if isinstance(result, Exception):
            logger.warning("Retriever %s failed: %s", key, result)
            results[key] = []
        else:
            results[key] = result

    return results


def _retrieve_bm25(
    query: str,
    filters: MetadataFilters,
    limit: int,
    sub_queries: list[str],
) -> list[RetrievedChunk]:
    seen: set[str] = set()
    chunks: list[RetrievedChunk] = []
    search_queries = sub_queries[:3] if sub_queries else [query]

    for sq in search_queries:
        hits = typesense_service.search_bm25(
            sq,
            filters.project_id,
            limit=limit,
            file_ids=filters.file_ids,
            file_types=filters.file_types,
        )
        for hit in hits:
            cid = hit["chunk_id"]
            if cid in seen:
                continue
            seen.add(cid)
            chunks.append(_hit_to_chunk(hit, "bm25"))
        if len(chunks) >= limit:
            break

    return chunks[:limit]


def _retrieve_vector(
    query: str,
    filters: MetadataFilters,
    limit: int,
) -> list[RetrievedChunk]:
    model = get_embedding_model()
    vector = model.embed_query(query)
    hits = qdrant_service.search_vectors(
        vector,
        filters.project_id,
        limit=limit,
        file_ids=filters.file_ids,
        file_types=filters.file_types,
    )
    return [_hit_to_chunk(hit, "vector") for hit in hits]


async def _retrieve_parent(
    db: AsyncIOMotorDatabase,
    query: str,
    filters: MetadataFilters,
    limit: int,
) -> list[RetrievedChunk]:
    seed = await asyncio.to_thread(_retrieve_vector, query, filters, min(limit, 8))
    if not seed:
        seed = await asyncio.to_thread(_retrieve_bm25, query, filters, min(limit, 8), [query])

    rel_repo = RelationshipRepository(db)
    chunk_repo = ChunkRepository(db)
    seen: set[str] = {c.chunk_id for c in seed}
    output = list(seed)

    for chunk in seed[:5]:
        parent_rel = await rel_repo.get_parent(chunk.chunk_id, "chunk", "section")
        if not parent_rel:
            continue
        section_id = parent_rel["parent_id"]
        section_chunks = await rel_repo.get_children(section_id, "section", "chunk")
        chunk_ids = [r["child_id"] for r in section_chunks]
        docs = await chunk_repo.get_by_chunk_ids(chunk_ids)
        for doc in docs:
            cid = doc["chunk_id"]
            if cid in seen:
                continue
            seen.add(cid)
            output.append(_doc_to_chunk(doc, "parent", score=0.6))

    return output[:limit]


async def _retrieve_structure(
    db: AsyncIOMotorDatabase,
    query: str,
    filters: MetadataFilters,
    limit: int,
) -> list[RetrievedChunk]:
    chunk_repo = ChunkRepository(db)
    structure_repo = StructureRepository(db)
    chunks = await chunk_repo.list_by_project_id(filters.project_id)

    if filters.file_ids:
        allowed = set(filters.file_ids)
        chunks = [c for c in chunks if c.get("file_id") in allowed]

    query_terms = {t.lower() for t in re.findall(r"\w+", query) if len(t) > 2}
    section_hits: dict[str, float] = {}

    file_ids = {c["file_id"] for c in chunks}
    for file_id in file_ids:
        structure = await structure_repo.get_by_file_id(file_id)
        if not structure:
            continue
        for section in structure.get("sections", []):
            heading = (section.get("heading") or "").lower()
            content_preview = (section.get("content") or "")[:500].lower()
            score = sum(1 for term in query_terms if term in heading or term in content_preview)
            if score > 0:
                section_hits[section["section_id"]] = section_hits.get(section["section_id"], 0) + score

    ranked_sections = sorted(section_hits.items(), key=lambda x: x[1], reverse=True)
    top_section_ids = {sid for sid, _ in ranked_sections[:10]}

    output: list[RetrievedChunk] = []
    seen: set[str] = set()
    for doc in chunks:
        sid = doc.get("section_id", "")
        if sid not in top_section_ids:
            continue
        cid = doc["chunk_id"]
        if cid in seen:
            continue
        seen.add(cid)
        output.append(_doc_to_chunk(doc, "structure", score=section_hits.get(sid, 0.5)))
        if len(output) >= limit:
            break

    if not output:
        section_match = re.search(
            r"\b(?:section|table|figure|chapter|appendix)\s*([\d.]+)",
            query,
            re.I,
        )
        if section_match:
            target = section_match.group(0).lower()
            for doc in chunks:
                heading = (doc.get("heading") or "").lower()
                if target in heading:
                    output.append(_doc_to_chunk(doc, "structure"))
                    if len(output) >= limit:
                        break

    return output[:limit]


def _retrieve_vision(
    query: str,
    filters: MetadataFilters,
    limit: int,
) -> list[RetrievedChunk]:
    vision_types = list(_IMAGE_TYPES)
    if filters.file_types:
        vision_types = [t for t in filters.file_types if t.lower() in _IMAGE_TYPES] or vision_types

    hits = typesense_service.search_bm25(
        query,
        filters.project_id,
        limit=limit,
        file_ids=filters.file_ids,
        file_types=vision_types,
    )
    if not hits:
        vector_hits = qdrant_service.search_vectors(
            get_embedding_model().embed_query(query),
            filters.project_id,
            limit=limit,
            file_ids=filters.file_ids,
            file_types=vision_types,
        )
        hits = vector_hits

    return [_hit_to_chunk(hit, "vision") for hit in hits]
