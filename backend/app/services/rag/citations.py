"""Citation formatting and validation."""

import re
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.repositories.chunk_repository import ChunkRepository
from app.services.rag.models import Citation, RetrievedChunk


def build_citations(chunks: list[RetrievedChunk]) -> list[Citation]:
    seen: set[str] = set()
    citations: list[Citation] = []
    for chunk in chunks:
        if chunk.chunk_id in seen:
            continue
        seen.add(chunk.chunk_id)
        citations.append(chunk.citation())
    return citations


def citations_to_sources(citations: list[Citation]) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    seen_files: set[str] = set()
    for citation in citations:
        key = f"{citation.document_name}:{citation.page}"
        if key in seen_files:
            continue
        seen_files.add(key)
        sources.append({
            "filename": citation.document_name,
            "page": citation.page,
            "section": citation.section,
            "chunk_id": citation.chunk_id,
            "display": citation.to_display(),
        })
    return sources


async def validate_citations(
    db: AsyncIOMotorDatabase,
    chunks: list[RetrievedChunk],
) -> tuple[bool, list[str]]:
    repo = ChunkRepository(db)
    errors: list[str] = []

    for chunk in chunks:
        doc = await repo.get_by_chunk_id(chunk.chunk_id)
        if doc is None:
            errors.append(f"Missing chunk: {chunk.chunk_id}")
            continue
        if doc.get("file_id") != chunk.file_id:
            errors.append(f"File mismatch for chunk {chunk.chunk_id}")

    return len(errors) == 0, errors


def validate_answer_citations(answer: str, citations: list[Citation]) -> tuple[bool, list[str]]:
    """Rule-based check: major claims should reference available sources."""
    if not citations:
        if len(answer.split()) > 30:
            return False, ["No citations available for a detailed answer"]
        return True, []

    source_names = {c.document_name.lower() for c in citations}
    sentences = re.split(r"(?<=[.!?])\s+", answer)
    unsupported: list[str] = []

    claim_patterns = re.compile(
        r"\b(is|are|was|were|must|will|costs?|includes?|requires?|provides?)\b",
        re.I,
    )

    for sentence in sentences:
        if len(sentence) < 40 or not claim_patterns.search(sentence):
            continue
        if not any(name in sentence.lower() for name in source_names):
            if re.search(r"\[\d+\]|\[Source:", sentence):
                continue
            unsupported.append(sentence[:120])

    return len(unsupported) == 0, unsupported[:5]
