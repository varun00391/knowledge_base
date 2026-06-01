"""Create parent-child relationship mappings: Project → Document → Section → Chunk."""

from typing import Any

from app.core.logging.setup import get_logger

logger = get_logger(__name__)


def build_relationships(
    file_doc: dict[str, Any],
    structure: dict[str, Any],
    chunks: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    project_id = file_doc["project_id"]
    file_id = file_doc["file_id"]
    relationships: list[dict[str, Any]] = []

    relationships.append({
        "parent_id": project_id,
        "parent_type": "project",
        "child_id": file_id,
        "child_type": "document",
        "project_id": project_id,
    })

    sections = structure.get("sections", [])
    for section in sections:
        section_id = section["section_id"]
        relationships.append({
            "parent_id": file_id,
            "parent_type": "document",
            "child_id": section_id,
            "child_type": "section",
            "project_id": project_id,
            "metadata": {
                "file_id": file_id,
                "heading": section.get("heading", ""),
                "level": section.get("level", 1),
            },
        })

    section_chunk_map: dict[str, list[str]] = {}
    for chunk in chunks:
        sid = chunk.get("section_id", "")
        section_chunk_map.setdefault(sid, []).append(chunk["chunk_id"])

    for section_id, chunk_ids in section_chunk_map.items():
        for chunk_id in chunk_ids:
            relationships.append({
                "parent_id": section_id,
                "parent_type": "section",
                "child_id": chunk_id,
                "child_type": "chunk",
                "project_id": project_id,
                "metadata": {"file_id": file_id},
            })

    logger.info(
        "Built %d relationships for file %s (%d sections, %d chunks)",
        len(relationships), file_id, len(sections), len(chunks),
    )
    return relationships
