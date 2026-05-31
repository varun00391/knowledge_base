import pytest

from app.processing.extractors.text_extractor import TextExtractor
from app.processing.pipeline import normalize_content


def test_text_extractor():
    content = b"Hello KnowledgeOS\nSecond line"
    result = TextExtractor().extract(content, "notes.txt")
    assert len(result.raw_segments) == 1
    assert "Hello KnowledgeOS" in result.raw_segments[0]["text"]
    assert result.metadata["word_count"] == 4


def test_normalize_content():
    from app.processing.extractors.base import ExtractorResult

    extraction = ExtractorResult(
        raw_segments=[{"text": "Sample", "location": "page_1"}],
        metadata={"word_count": 1},
    )
    normalized = normalize_content("file-123", extraction)
    assert normalized["file_id"] == "file-123"
    assert normalized["content"][0]["location"] == "page_1"
