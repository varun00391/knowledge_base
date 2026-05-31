from typing import Any

from app.processing.extractors.base import ExtractorResult
from app.processing.extractors.docx_extractor import DOCXExtractor
from app.processing.extractors.pdf_extractor import PDFExtractor
from app.processing.extractors.pptx_extractor import PPTXExtractor
from app.processing.extractors.text_extractor import TextExtractor
from app.processing.extractors.xlsx_extractor import XLSXExtractor


def get_extractor(file_type: str):
    extractors = {
        "pdf": PDFExtractor(),
        "docx": DOCXExtractor(),
        "pptx": PPTXExtractor(),
        "xlsx": XLSXExtractor(),
        "txt": TextExtractor(),
        "md": TextExtractor(),
        "markdown": TextExtractor(),
    }
    extractor = extractors.get(file_type.lower())
    if extractor is None:
        raise ValueError(f"No extractor available for file type: {file_type}")
    return extractor


def extract_content(file_bytes: bytes, filename: str, file_type: str) -> ExtractorResult:
    extractor = get_extractor(file_type)
    return extractor.extract(file_bytes, filename)


def normalize_content(file_id: str, extraction: ExtractorResult) -> dict[str, Any]:
    content = [
        {"text": segment["text"], "location": segment["location"]}
        for segment in extraction.raw_segments
        if segment.get("text")
    ]
    return {
        "file_id": file_id,
        "content": content,
    }
