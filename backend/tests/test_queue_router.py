from app.core.constants import (
    AUDIO_VIDEO_QUEUE,
    DOCUMENT_QUEUE,
    VISION_QUEUE,
)
from app.workers.queue_router import route_file_to_queue


def test_route_document_types():
    assert route_file_to_queue("pdf") == DOCUMENT_QUEUE
    assert route_file_to_queue("docx") == DOCUMENT_QUEUE
    assert route_file_to_queue("txt") == DOCUMENT_QUEUE


def test_route_vision_types():
    assert route_file_to_queue("png") == VISION_QUEUE
    assert route_file_to_queue("jpg") == VISION_QUEUE


def test_route_media_types():
    assert route_file_to_queue("mp4") == AUDIO_VIDEO_QUEUE
    assert route_file_to_queue("mp3") == AUDIO_VIDEO_QUEUE
