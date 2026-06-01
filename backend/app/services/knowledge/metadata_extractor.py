"""Extract document-level metadata from files and their extraction results."""

import io
from datetime import datetime, timezone
from typing import Any

import fitz
from docx import Document as DocxDocument

from app.core.logging.setup import get_logger

logger = get_logger(__name__)


def extract_metadata(
    file_bytes: bytes,
    file_doc: dict[str, Any],
    extraction_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    file_type = file_doc.get("file_type", "").lower()
    filename = file_doc.get("filename", "")
    file_id = file_doc["file_id"]
    project_id = file_doc["project_id"]

    metadata: dict[str, Any] = {
        "file_id": file_id,
        "project_id": project_id,
        "file_name": filename,
        "file_type": file_type,
        "file_size": file_doc.get("file_size", len(file_bytes)),
        "author": None,
        "language": None,
        "created_date": None,
        "modified_date": None,
    }

    try:
        type_meta = _extract_type_specific_metadata(file_bytes, file_type)
        metadata.update({k: v for k, v in type_meta.items() if v is not None})
    except Exception:
        logger.warning("Could not extract type-specific metadata for %s", file_id)

    if extraction_metadata:
        metadata["page_count"] = extraction_metadata.get("page_count")
        metadata["word_count"] = extraction_metadata.get("word_count")
        metadata["slide_count"] = extraction_metadata.get("slide_count")
        metadata["sheet_count"] = extraction_metadata.get("sheet_count")

    return metadata


def _extract_type_specific_metadata(file_bytes: bytes, file_type: str) -> dict[str, Any]:
    if file_type == "pdf":
        return _extract_pdf_metadata(file_bytes)
    if file_type == "docx":
        return _extract_docx_metadata(file_bytes)
    return {}


def _extract_pdf_metadata(file_bytes: bytes) -> dict[str, Any]:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pdf_meta = doc.metadata or {}
    result: dict[str, Any] = {
        "author": pdf_meta.get("author") or None,
        "language": None,
    }
    creation = pdf_meta.get("creationDate")
    if creation:
        result["created_date"] = _parse_pdf_date(creation)
    mod = pdf_meta.get("modDate")
    if mod:
        result["modified_date"] = _parse_pdf_date(mod)
    doc.close()
    return result


def _extract_docx_metadata(file_bytes: bytes) -> dict[str, Any]:
    document = DocxDocument(io.BytesIO(file_bytes))
    props = document.core_properties
    result: dict[str, Any] = {
        "author": props.author or None,
        "language": props.language or None,
    }
    if props.created:
        result["created_date"] = props.created.isoformat() if isinstance(props.created, datetime) else str(props.created)
    if props.modified:
        result["modified_date"] = props.modified.isoformat() if isinstance(props.modified, datetime) else str(props.modified)
    return result


def _parse_pdf_date(date_str: str) -> str | None:
    if not date_str:
        return None
    cleaned = date_str.replace("D:", "").replace("'", "")
    try:
        dt = datetime.strptime(cleaned[:14], "%Y%m%d%H%M%S")
        return dt.replace(tzinfo=timezone.utc).isoformat()
    except (ValueError, IndexError):
        return cleaned or None
