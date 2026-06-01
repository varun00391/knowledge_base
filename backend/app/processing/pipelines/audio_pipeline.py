"""Audio processing pipeline: Speech-to-Text (Whisper) → Transcript → Normalization.

Supported formats: MP3, WAV, AAC, M4A
"""

import os
import tempfile
from typing import Any

from app.core.logging.setup import get_logger
from app.processing.extractors.base import ExtractorResult

logger = get_logger(__name__)

SUPPORTED_AUDIO_TYPES = {"mp3", "wav", "aac", "m4a"}


def process_audio(file_bytes: bytes, filename: str, file_type: str) -> ExtractorResult:
    segments: list[dict[str, str]] = []
    metadata: dict[str, Any] = {"file_type": file_type}

    transcript = _transcribe_audio(file_bytes, file_type)
    if transcript:
        segments.append({"text": transcript, "location": "full_transcript"})
        metadata["transcribed"] = True
        metadata["word_count"] = len(transcript.split())
    else:
        metadata["transcribed"] = False
        metadata["word_count"] = 0

    return ExtractorResult(raw_segments=segments, metadata=metadata)


def _transcribe_audio(file_bytes: bytes, file_type: str) -> str:
    try:
        import whisper

        with tempfile.NamedTemporaryFile(suffix=f".{file_type}", delete=False) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        try:
            model = whisper.load_model("base")
            result = model.transcribe(tmp_path)
            text = result.get("text", "").strip()
            logger.info("Whisper transcribed %d characters from audio", len(text))
            return text
        finally:
            os.unlink(tmp_path)

    except ImportError:
        logger.warning("openai-whisper not available, skipping audio transcription")
        return ""
    except Exception:
        logger.warning("Audio transcription failed", exc_info=True)
        return ""


def normalize_audio_content(file_id: str, extraction: ExtractorResult) -> dict[str, Any]:
    content = [
        {"text": segment["text"], "location": segment["location"]}
        for segment in extraction.raw_segments
        if segment.get("text")
    ]
    return {"file_id": file_id, "content": content}
