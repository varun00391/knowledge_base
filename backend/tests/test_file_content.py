from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.dependencies.db import get_db
from app.core.constants import FileStatus
from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_file_content_success(client):
    mock_db = AsyncMock()

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with patch("app.api.routes.file_content.FileService") as service_mock:
        instance = service_mock.return_value
        instance.get_file_content = AsyncMock(
            return_value={
                "file_id": "file-1",
                "file_name": "azure_vm_guide.pdf",
                "status": FileStatus.COMPLETED,
                "content": "Azure Virtual Machines\n\nAzure Networking",
            }
        )
        response = await client.get("/api/v1/files/file-1/content")

    assert response.status_code == 200
    body = response.json()
    assert body["file_id"] == "file-1"
    assert body["file_name"] == "azure_vm_guide.pdf"
    assert "Azure Virtual Machines" in body["content"]
    assert "page_1" not in body["content"]
