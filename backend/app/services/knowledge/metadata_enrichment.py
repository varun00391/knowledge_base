"""Enrich chunks with document, section, and chunk-level metadata."""

from typing import Any

from app.core.logging.setup import get_logger

logger = get_logger(__name__)


def enrich_chunks(
    chunks: list[dict[str, Any]],
    file_doc: dict[str, Any],
    document_metadata: dict[str, Any],
    structure: dict[str, Any],
) -> list[dict[str, Any]]:
    section_lookup: dict[str, dict[str, Any]] = {}
    for section in structure.get("sections", []):
        section_lookup[section["section_id"]] = section

    doc_meta = {
        "project_id": file_doc["project_id"],
        "document_id": file_doc["file_id"],
        "file_type": file_doc.get("file_type", ""),
        "file_name": file_doc.get("filename", ""),
        "author": document_metadata.get("author"),
        "language": document_metadata.get("language"),
    }

    for chunk in chunks:
        section_id = chunk.get("section_id")
        section = section_lookup.get(section_id, {})

        chunk["metadata"] = {
            "document": doc_meta,
            "section": {
                "section_id": section_id,
                "section_name": section.get("heading", ""),
                "heading": section.get("heading", ""),
                "page_number": section.get("page_number") or chunk.get("page_number"),
                "level": section.get("level", 1),
            },
            "chunk": {
                "chunk_id": chunk["chunk_id"],
                "chunk_index": chunk.get("chunk_index", 0),
                "source_location": f"page_{section.get('page_number', 'unknown')}",
                "source_information": f"{file_doc.get('filename', '')} > {section.get('heading', 'Document')}",
                "token_count_approx": chunk.get("token_count_approx", 0),
            },
        }

    logger.info("Enriched %d chunks for file %s", len(chunks), file_doc["file_id"])
    return chunks
