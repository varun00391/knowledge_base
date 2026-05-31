import fitz

from app.processing.extractors.base import ExtractorResult, count_words


class PDFExtractor:
    def extract(self, file_bytes: bytes, filename: str) -> ExtractorResult:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        segments: list[dict[str, str]] = []
        total_words = 0

        for page_index, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            if text:
                segments.append({"text": text, "location": f"page_{page_index}"})
                total_words += count_words(text)

        metadata = {
            "page_count": doc.page_count,
            "word_count": total_words,
            "file_type": "pdf",
        }
        doc.close()
        return ExtractorResult(raw_segments=segments, metadata=metadata)
