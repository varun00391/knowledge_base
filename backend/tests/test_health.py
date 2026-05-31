from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.dependencies.db import get_db
from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_readiness_check_success(client):
    mock_db = AsyncMock()
    mock_db.command = AsyncMock(return_value={"ok": 1})

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with patch("app.api.routes.health.StorageService") as storage_mock:
        storage_mock.return_value.check_health.return_value = True
        response = await client.get("/ready")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["checks"]["mongodb"] == "ok"
    assert body["checks"]["minio"] == "ok"


@pytest.mark.asyncio
async def test_readiness_check_minio_failure(client):
    mock_db = AsyncMock()
    mock_db.command = AsyncMock(return_value={"ok": 1})

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with patch("app.api.routes.health.StorageService") as storage_mock:
        storage_mock.return_value.check_health.return_value = False
        response = await client.get("/ready")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "not_ready"
    assert body["checks"]["minio"] == "error"
