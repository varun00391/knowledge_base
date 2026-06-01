"""Image processing pipeline: OCR → Vision Analysis → Normalization.

Supported formats: PNG, JPG, JPEG, WEBP, TIFF
"""

import io
from typing import Any

from app.core.logging.setup import get_logger
from app.processing.extractors.base import ExtractorResult

logger = get_logger(__name__)

SUPPORTED_IMAGE_TYPES = {"png", "jpg", "jpeg", "webp", "tiff"}


def process_image(file_bytes: bytes, filename: str, file_type: str) -> ExtractorResult:
    segments: list[dict[str, str]] = []
    metadata: dict[str, Any] = {"file_type": file_type}

    ocr_text = _run_ocr(file_bytes, file_type)
    if ocr_text:
        segments.append({"text": ocr_text, "location": "ocr_text"})
        metadata["ocr_extracted"] = True
    else:
        metadata["ocr_extracted"] = False

    vision_description = _run_vision_analysis(file_bytes, file_type)
    if vision_description:
        segments.append({"text": vision_description, "location": "vision_analysis"})
        metadata["vision_analyzed"] = True
    else:
        metadata["vision_analyzed"] = False

    metadata["word_count"] = sum(len(s["text"].split()) for s in segments)

    return ExtractorResult(raw_segments=segments, metadata=metadata)


def _run_ocr(file_bytes: bytes, file_type: str) -> str:
    try:
        from PIL import Image
        import pytesseract

        image = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(image).strip()
        logger.info("OCR extracted %d characters", len(text))
        return text
    except ImportError:
        logger.warning("pytesseract or Pillow not available, skipping OCR")
        return ""
    except Exception:
        logger.warning("OCR extraction failed", exc_info=True)
        return ""


def _run_vision_analysis(file_bytes: bytes, file_type: str) -> str:
    """Placeholder for Vision LLM analysis. Returns basic image info."""
    try:
        from PIL import Image

        image = Image.open(io.BytesIO(file_bytes))
        width, height = image.size
        mode = image.mode
        description = (
            f"Image dimensions: {width}x{height} pixels. "
            f"Color mode: {mode}. Format: {file_type.upper()}."
        )
        logger.info("Vision analysis completed for %s image (%dx%d)", file_type, width, height)
        return description
    except ImportError:
        logger.warning("Pillow not available, skipping vision analysis")
        return ""
    except Exception:
        logger.warning("Vision analysis failed", exc_info=True)
        return ""


def normalize_image_content(file_id: str, extraction: ExtractorResult) -> dict[str, Any]:
    content = [
        {"text": segment["text"], "location": segment["location"]}
        for segment in extraction.raw_segments
        if segment.get("text")
    ]
    return {"file_id": file_id, "content": content}
