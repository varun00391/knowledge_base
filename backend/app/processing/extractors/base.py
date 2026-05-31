from typing import Any, Protocol


class ExtractorResult:
    def __init__(
        self,
        raw_segments: list[dict[str, str]],
        metadata: dict[str, Any],
    ) -> None:
        self.raw_segments = raw_segments
        self.metadata = metadata


class BaseExtractor(Protocol):
    def extract(self, file_bytes: bytes, filename: str) -> ExtractorResult: ...


def count_words(text: str) -> int:
    return len(text.split())
