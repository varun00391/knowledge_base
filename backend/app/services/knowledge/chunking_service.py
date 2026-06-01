"""Recursive chunking service that splits content into retrieval-optimized chunks."""

import uuid
from typing import Any

from app.core.config.settings import settings
from app.core.logging.setup import get_logger

logger = get_logger(__name__)

APPROX_CHARS_PER_TOKEN = 4


def create_chunks(
    file_id: str,
    project_id: str,
    structure: dict[str, Any],
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[dict[str, Any]]:
    chunk_size = chunk_size or settings.chunk_size_tokens
    chunk_overlap = chunk_overlap or settings.chunk_overlap_tokens

    max_chars = chunk_size * APPROX_CHARS_PER_TOKEN
    overlap_chars = chunk_overlap * APPROX_CHARS_PER_TOKEN

    sections = structure.get("sections", [])
    all_chunks: list[dict[str, Any]] = []
    chunk_index = 0

    for section in sections:
        section_id = section.get("section_id", str(uuid.uuid4()))
        content = section.get("content", "")
        heading = section.get("heading", "")
        page_number = section.get("page_number")

        if not content.strip():
            continue

        text_chunks = _recursive_split(content, max_chars, overlap_chars)

        for text in text_chunks:
            chunk_id = str(uuid.uuid4())
            all_chunks.append({
                "chunk_id": chunk_id,
                "file_id": file_id,
                "project_id": project_id,
                "section_id": section_id,
                "chunk_index": chunk_index,
                "content": text,
                "heading": heading,
                "page_number": page_number,
                "token_count_approx": len(text) // APPROX_CHARS_PER_TOKEN,
            })
            chunk_index += 1

    logger.info("Created %d chunks for file %s", len(all_chunks), file_id)
    return all_chunks


_SEPARATORS = ["\n\n", "\n", ". ", "! ", "? ", "; ", ", ", " "]


def _recursive_split(
    text: str,
    max_chars: int,
    overlap_chars: int,
    separators: list[str] | None = None,
) -> list[str]:
    if not text.strip():
        return []

    if len(text) <= max_chars:
        return [text.strip()]

    if separators is None:
        separators = list(_SEPARATORS)

    sep = separators[0] if separators else ""
    remaining_separators = separators[1:] if separators else []

    parts = text.split(sep) if sep else list(text)
    chunks: list[str] = []
    current_parts: list[str] = []
    current_len = 0

    for part in parts:
        part_len = len(part) + len(sep)

        if current_len + part_len > max_chars and current_parts:
            merged = sep.join(current_parts).strip()
            if merged:
                if len(merged) > max_chars and remaining_separators:
                    chunks.extend(_recursive_split(merged, max_chars, overlap_chars, remaining_separators))
                else:
                    chunks.append(merged)

            overlap_parts: list[str] = []
            overlap_len = 0
            for p in reversed(current_parts):
                if overlap_len + len(p) + len(sep) > overlap_chars:
                    break
                overlap_parts.insert(0, p)
                overlap_len += len(p) + len(sep)

            current_parts = overlap_parts
            current_len = overlap_len

        current_parts.append(part)
        current_len += part_len

    if current_parts:
        merged = sep.join(current_parts).strip()
        if merged:
            if len(merged) > max_chars and remaining_separators:
                chunks.extend(_recursive_split(merged, max_chars, overlap_chars, remaining_separators))
            else:
                chunks.append(merged)

    return chunks
