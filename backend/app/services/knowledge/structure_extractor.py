"""Extract document structure: sections, headings, tables, figures, and hierarchy."""

import io
import re
import uuid
from typing import Any

import fitz
from docx import Document as DocxDocument

from app.core.logging.setup import get_logger

logger = get_logger(__name__)


def extract_structure(
    file_bytes: bytes,
    file_doc: dict[str, Any],
    normalized_content: dict[str, Any] | None = None,
) -> dict[str, Any]:
    file_type = file_doc.get("file_type", "").lower()
    file_id = file_doc["file_id"]
    project_id = file_doc["project_id"]

    sections: list[dict[str, Any]] = []

    try:
        if file_type == "pdf":
            sections = _extract_pdf_structure(file_bytes)
        elif file_type == "docx":
            sections = _extract_docx_structure(file_bytes)
        elif file_type in ("pptx",):
            sections = _extract_presentation_structure(normalized_content)
        elif file_type in ("xlsx",):
            sections = _extract_spreadsheet_structure(normalized_content)
        else:
            sections = _extract_text_structure(normalized_content)
    except Exception:
        logger.warning("Could not extract structure for %s, using flat structure", file_id)
        sections = _fallback_flat_structure(normalized_content)

    return {
        "file_id": file_id,
        "project_id": project_id,
        "file_type": file_type,
        "sections": sections,
        "section_count": len(sections),
    }


def _extract_pdf_structure(file_bytes: bytes) -> list[dict[str, Any]]:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    toc = doc.get_toc()
    sections: list[dict[str, Any]] = []

    if toc:
        for level, title, page_num in toc:
            sections.append({
                "section_id": str(uuid.uuid4()),
                "heading": title,
                "level": level,
                "page_number": page_num,
                "content": "",
            })
        _fill_section_content(doc, sections)
    else:
        for page_idx in range(doc.page_count):
            page = doc[page_idx]
            text = page.get_text().strip()
            if text:
                heading = _infer_heading(text)
                sections.append({
                    "section_id": str(uuid.uuid4()),
                    "heading": heading or f"Page {page_idx + 1}",
                    "level": 1,
                    "page_number": page_idx + 1,
                    "content": text,
                })

    doc.close()
    return sections


def _fill_section_content(doc: fitz.Document, sections: list[dict[str, Any]]) -> None:
    """Assign page content to the closest preceding TOC section."""
    page_texts: dict[int, str] = {}
    for page_idx in range(doc.page_count):
        text = doc[page_idx].get_text().strip()
        if text:
            page_texts[page_idx + 1] = text

    for i, section in enumerate(sections):
        start_page = section["page_number"]
        end_page = sections[i + 1]["page_number"] if i + 1 < len(sections) else doc.page_count + 1
        parts = [page_texts[p] for p in range(start_page, end_page) if p in page_texts]
        section["content"] = "\n\n".join(parts)


def _extract_docx_structure(file_bytes: bytes) -> list[dict[str, Any]]:
    document = DocxDocument(io.BytesIO(file_bytes))
    sections: list[dict[str, Any]] = []
    current_section: dict[str, Any] | None = None
    content_parts: list[str] = []
    para_counter = 0

    for paragraph in document.paragraphs:
        para_counter += 1
        style_name = (paragraph.style.name or "").lower() if paragraph.style else ""
        text = paragraph.text.strip()

        if "heading" in style_name and text:
            if current_section is not None:
                current_section["content"] = "\n".join(content_parts)
                sections.append(current_section)
                content_parts = []

            level = _parse_heading_level(style_name)
            current_section = {
                "section_id": str(uuid.uuid4()),
                "heading": text,
                "level": level,
                "page_number": None,
                "content": "",
            }
        elif text:
            content_parts.append(text)

    if current_section is not None:
        current_section["content"] = "\n".join(content_parts)
        sections.append(current_section)
    elif content_parts:
        sections.append({
            "section_id": str(uuid.uuid4()),
            "heading": "Document",
            "level": 1,
            "page_number": 1,
            "content": "\n".join(content_parts),
        })

    return sections


def _extract_presentation_structure(
    normalized_content: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    sections: list[dict[str, Any]] = []
    if not normalized_content:
        return sections

    for segment in normalized_content.get("content", []):
        location = segment.get("location", "")
        text = segment.get("text", "")
        slide_num = _parse_location_number(location, "slide_")
        heading = text.split("\n")[0][:100] if text else location
        sections.append({
            "section_id": str(uuid.uuid4()),
            "heading": heading,
            "level": 1,
            "page_number": slide_num,
            "content": text,
        })

    return sections


def _extract_spreadsheet_structure(
    normalized_content: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    sections: list[dict[str, Any]] = []
    if not normalized_content:
        return sections

    for segment in normalized_content.get("content", []):
        location = segment.get("location", "")
        text = segment.get("text", "")
        sheet_name = location.replace("sheet_", "") if location.startswith("sheet_") else location
        sections.append({
            "section_id": str(uuid.uuid4()),
            "heading": f"Sheet: {sheet_name}",
            "level": 1,
            "page_number": None,
            "content": text,
        })

    return sections


def _extract_text_structure(
    normalized_content: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    if not normalized_content:
        return []

    all_text = ""
    for segment in normalized_content.get("content", []):
        all_text += segment.get("text", "") + "\n"

    all_text = all_text.strip()
    if not all_text:
        return []

    lines = all_text.split("\n")
    sections: list[dict[str, Any]] = []
    current_heading = "Document"
    content_parts: list[str] = []

    for line in lines:
        stripped = line.strip()
        if _is_markdown_heading(stripped):
            if content_parts:
                sections.append({
                    "section_id": str(uuid.uuid4()),
                    "heading": current_heading,
                    "level": 1,
                    "page_number": None,
                    "content": "\n".join(content_parts),
                })
                content_parts = []
            current_heading = stripped.lstrip("#").strip()
        elif stripped:
            content_parts.append(stripped)

    if content_parts or not sections:
        sections.append({
            "section_id": str(uuid.uuid4()),
            "heading": current_heading,
            "level": 1,
            "page_number": None,
            "content": "\n".join(content_parts),
        })

    return sections


def _fallback_flat_structure(
    normalized_content: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    if not normalized_content:
        return [{
            "section_id": str(uuid.uuid4()),
            "heading": "Document",
            "level": 1,
            "page_number": 1,
            "content": "",
        }]

    sections: list[dict[str, Any]] = []
    for segment in normalized_content.get("content", []):
        sections.append({
            "section_id": str(uuid.uuid4()),
            "heading": segment.get("location", "section"),
            "level": 1,
            "page_number": _parse_location_number(segment.get("location", ""), "page_"),
            "content": segment.get("text", ""),
        })
    return sections or [{
        "section_id": str(uuid.uuid4()),
        "heading": "Document",
        "level": 1,
        "page_number": 1,
        "content": "",
    }]


def _infer_heading(text: str) -> str | None:
    first_line = text.split("\n")[0].strip()
    if len(first_line) < 120 and not first_line.endswith("."):
        return first_line
    return None


def _parse_heading_level(style_name: str) -> int:
    match = re.search(r"heading\s*(\d+)", style_name)
    return int(match.group(1)) if match else 1


def _parse_location_number(location: str, prefix: str) -> int | None:
    if location.startswith(prefix):
        try:
            return int(location[len(prefix):])
        except ValueError:
            pass
    return None


def _is_markdown_heading(line: str) -> bool:
    return bool(line) and line.startswith("#") and len(line) > 1
