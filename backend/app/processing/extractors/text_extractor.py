from app.processing.extractors.base import ExtractorResult, count_words


class TextExtractor:
    def extract(self, file_bytes: bytes, filename: str) -> ExtractorResult:
        text = file_bytes.decode("utf-8", errors="replace").strip()
        segments: list[dict[str, str]] = []
        if text:
            segments.append({"text": text, "location": "full_document"})

        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "txt"
        metadata = {
            "word_count": count_words(text),
            "file_type": ext if ext in {"txt", "md", "markdown"} else "txt",
        }
        return ExtractorResult(raw_segments=segments, metadata=metadata)
