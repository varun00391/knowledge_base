import io

from pptx import Presentation

from app.processing.extractors.base import ExtractorResult, count_words


class PPTXExtractor:
    def extract(self, file_bytes: bytes, filename: str) -> ExtractorResult:
        presentation = Presentation(io.BytesIO(file_bytes))
        segments: list[dict[str, str]] = []
        total_words = 0

        for slide_index, slide in enumerate(presentation.slides, start=1):
            texts: list[str] = []
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text = shape.text.strip()
                    if text:
                        texts.append(text)
            if texts:
                combined = "\n".join(texts)
                segments.append({"text": combined, "location": f"slide_{slide_index}"})
                total_words += count_words(combined)

        metadata = {
            "slide_count": len(presentation.slides),
            "word_count": total_words,
            "file_type": "pptx",
        }
        return ExtractorResult(raw_segments=segments, metadata=metadata)
