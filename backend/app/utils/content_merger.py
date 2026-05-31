from typing import Any


def merge_normalized_content(normalized_content: dict[str, Any] | None) -> str:
    """Merge page/section segments into a single readable text document."""
    if not normalized_content:
        return ""

    segments = normalized_content.get("content", [])
    if not isinstance(segments, list):
        return ""

    texts: list[str] = []
    for segment in segments:
        if not isinstance(segment, dict):
            continue
        text = segment.get("text", "")
        if isinstance(text, str) and text.strip():
            texts.append(text.strip())

    return "\n\n".join(texts)
