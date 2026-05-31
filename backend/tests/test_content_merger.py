from app.utils.content_merger import merge_normalized_content


def test_merge_single_segment():
    normalized = {
        "file_id": "f1",
        "content": [{"text": "Hello world", "location": "page_1"}],
    }
    assert merge_normalized_content(normalized) == "Hello world"


def test_merge_multiple_segments():
    normalized = {
        "file_id": "f1",
        "content": [
            {"text": "First paragraph.", "location": "page_1"},
            {"text": "Second paragraph.", "location": "page_2"},
        ],
    }
    assert merge_normalized_content(normalized) == "First paragraph.\n\nSecond paragraph."


def test_merge_skips_empty_segments():
    normalized = {
        "file_id": "f1",
        "content": [
            {"text": "  ", "location": "page_1"},
            {"text": "Valid text", "location": "page_2"},
        ],
    }
    assert merge_normalized_content(normalized) == "Valid text"


def test_merge_empty_content():
    assert merge_normalized_content(None) == ""
    assert merge_normalized_content({}) == ""
    assert merge_normalized_content({"content": []}) == ""
