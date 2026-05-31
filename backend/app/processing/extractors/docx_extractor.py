import io

from docx import Document

from app.processing.extractors.base import ExtractorResult, count_words


class DOCXExtractor:
    def extract(self, file_bytes: bytes, filename: str) -> ExtractorResult:
        document = Document(io.BytesIO(file_bytes))
        segments: list[dict[str, str]] = []
        total_words = 0

        for index, paragraph in enumerate(document.paragraphs, start=1):
            text = paragraph.text.strip()
            if text:
                segments.append({"text": text, "location": f"paragraph_{index}"})
                total_words += count_words(text)

        metadata = {
            "paragraph_count": len(segments),
            "word_count": total_words,
            "file_type": "docx",
        }
        return ExtractorResult(raw_segments=segments, metadata=metadata)
