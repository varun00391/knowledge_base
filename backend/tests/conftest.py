from unittest.mock import AsyncMock, patch

import pytest


@pytest.fixture(autouse=True)
def mock_startup_dependencies():
    with (
        patch("app.main.connect_to_mongodb", new=AsyncMock()),
        patch("app.main.close_mongodb_connection", new=AsyncMock()),
        patch("app.main.ensure_indexes", new=AsyncMock()),
        patch("app.main.StorageService") as storage_mock,
    ):
        storage_mock.return_value.ensure_bucket.return_value = None
        yield
