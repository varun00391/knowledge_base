"""Video processing pipeline: Audio Extraction → Whisper → Normalization.

Supported formats: MP4, MOV, MKV, AVI
Future: Frame extraction for visual understanding.
"""

import os
import tempfile
from typing import Any

from app.core.logging.setup import get_logger
from app.processing.extractors.base import ExtractorResult

logger = get_logger(__name__)

SUPPORTED_VIDEO_TYPES = {"mp4", "mov", "mkv", "avi"}


def process_video(file_bytes: bytes, filename: str, file_type: str) -> ExtractorResult:
    segments: list[dict[str, str]] = []
    metadata: dict[str, Any] = {"file_type": file_type}

    audio_bytes = _extract_audio_from_video(file_bytes, file_type)
    if audio_bytes:
        transcript = _transcribe_audio_track(audio_bytes)
        if transcript:
            segments.append({"text": transcript, "location": "video_transcript"})
            metadata["transcribed"] = True
            metadata["word_count"] = len(transcript.split())
        else:
            metadata["transcribed"] = False
            metadata["word_count"] = 0
    else:
        metadata["transcribed"] = False
        metadata["word_count"] = 0
        metadata["audio_extraction_failed"] = True

    return ExtractorResult(raw_segments=segments, metadata=metadata)


def _extract_audio_from_video(file_bytes: bytes, file_type: str) -> bytes | None:
    try:
        import subprocess

        with tempfile.NamedTemporaryFile(suffix=f".{file_type}", delete=False) as video_tmp:
            video_tmp.write(file_bytes)
            video_path = video_tmp.name

        audio_path = video_path + ".wav"

        try:
            subprocess.run(
                [
                    "ffmpeg", "-i", video_path,
                    "-vn", "-acodec", "pcm_s16le",
                    "-ar", "16000", "-ac", "1",
                    audio_path, "-y",
                ],
                capture_output=True,
                timeout=300,
                check=True,
            )

            with open(audio_path, "rb") as f:
                audio_bytes = f.read()
            logger.info("Extracted audio from video (%d bytes)", len(audio_bytes))
            return audio_bytes

        finally:
            for path in (video_path, audio_path):
                if os.path.exists(path):
                    os.unlink(path)

    except FileNotFoundError:
        logger.warning("ffmpeg not available, cannot extract audio from video")
        return None
    except Exception:
        logger.warning("Audio extraction from video failed", exc_info=True)
        return None


def _transcribe_audio_track(audio_bytes: bytes) -> str:
    try:
        import whisper

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            model = whisper.load_model("base")
            result = model.transcribe(tmp_path)
            text = result.get("text", "").strip()
            logger.info("Whisper transcribed %d characters from video audio", len(text))
            return text
        finally:
            os.unlink(tmp_path)

    except ImportError:
        logger.warning("openai-whisper not available, skipping video transcription")
        return ""
    except Exception:
        logger.warning("Video audio transcription failed", exc_info=True)
        return ""


def normalize_video_content(file_id: str, extraction: ExtractorResult) -> dict[str, Any]:
    content = [
        {"text": segment["text"], "location": segment["location"]}
        for segment in extraction.raw_segments
        if segment.get("text")
    ]
    return {"file_id": file_id, "content": content}
