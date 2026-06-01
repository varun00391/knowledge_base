"""Contextual compression: dedup, relevance filter, conditional LLM summarization."""

import hashlib
import re

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.services.llm.factory import get_llm_provider
from app.services.rag.models import RetrievedChunk

logger = get_logger(__name__)

APPROX_CHARS_PER_TOKEN = 4


async def compress_chunks(
    query: str,
    chunks: list[RetrievedChunk],
    *,
    max_tokens: int | None = None,
    use_llm: bool = True,
) -> list[RetrievedChunk]:
    max_tokens = max_tokens or settings.rag_max_context_tokens
    deduped = _deduplicate(chunks)
    relevant = _filter_irrelevant(query, deduped)

    token_estimate = sum(len(c.content) // APPROX_CHARS_PER_TOKEN for c in relevant)
    if token_estimate <= max_tokens:
        return relevant

    trimmed = _trim_to_budget(relevant, max_tokens)
    if use_llm and settings.rag_enable_llm_compression and token_estimate > max_tokens * 1.2:
        try:
            return await _llm_compress(query, trimmed, max_tokens)
        except Exception:
            logger.warning("LLM compression failed, using trimmed chunks", exc_info=True)

    return trimmed


def _deduplicate(chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
    seen_hashes: set[str] = set()
    seen_ids: set[str] = set()
    output: list[RetrievedChunk] = []

    for chunk in chunks:
        if chunk.chunk_id in seen_ids:
            continue
        content_hash = hashlib.md5(chunk.content.strip().encode()).hexdigest()
        if content_hash in seen_hashes:
            continue
        seen_ids.add(chunk.chunk_id)
        seen_hashes.add(content_hash)
        output.append(chunk)

    return output


def _filter_irrelevant(query: str, chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
    terms = {t.lower() for t in re.findall(r"\w+", query) if len(t) > 2}
    if not terms:
        return chunks

    filtered: list[RetrievedChunk] = []
    for chunk in chunks:
        text = f"{chunk.content} {chunk.heading} {chunk.section_name}".lower()
        overlap = sum(1 for term in terms if term in text)
        if overlap > 0 or chunk.score >= 0.5:
            filtered.append(chunk)

    return filtered or chunks[: settings.rag_rerank_top_k]


def _trim_to_budget(chunks: list[RetrievedChunk], max_tokens: int) -> list[RetrievedChunk]:
    max_chars = max_tokens * APPROX_CHARS_PER_TOKEN
    total = 0
    output: list[RetrievedChunk] = []
    for chunk in chunks:
        chunk_len = len(chunk.content)
        if total + chunk_len > max_chars and output:
            remaining = max_chars - total
            if remaining > 200:
                chunk.content = chunk.content[:remaining] + "..."
                output.append(chunk)
            break
        output.append(chunk)
        total += chunk_len
    return output


async def _llm_compress(
    query: str,
    chunks: list[RetrievedChunk],
    max_tokens: int,
) -> list[RetrievedChunk]:
    llm = get_llm_provider()
    context = "\n\n---\n\n".join(
        f"[{i + 1}] {c.file_name} | {c.section_name or c.heading}\n{c.content[:1500]}"
        for i, c in enumerate(chunks)
    )
    prompt = f"""Compress the following retrieved context to fit ~{max_tokens} tokens.
Keep facts needed to answer the query. Preserve source indices [n].

Query: {query}

Context:
{context}

Return compressed context with the same [n] source markers."""
    compressed = await llm.complete(
        prompt,
        system="You compress RAG context without losing factual claims.",
        temperature=0.0,
        max_tokens=max_tokens * 2,
    )

    if chunks:
        chunks[0].content = compressed
        return [chunks[0]] + chunks[1:3]
    return chunks
