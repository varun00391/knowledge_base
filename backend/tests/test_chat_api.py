from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_list_chat_messages():
    mock_messages = [
        {
            "message_id": "msg-1",
            "project_id": "proj-1",
            "role": "user",
            "content": "What is AKS?",
            "sources": [],
            "created_at": datetime.now(timezone.utc),
        },
        {
            "message_id": "msg-2",
            "project_id": "proj-1",
            "role": "assistant",
            "content": "AKS is Azure Kubernetes Service.",
            "sources": [{"filename": "guide.pdf", "page": 1}],
            "created_at": datetime.now(timezone.utc),
        },
    ]

    with patch(
        "app.api.routes.chat.ChatService.list_messages",
        new=AsyncMock(return_value=mock_messages),
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/v1/projects/proj-1/chat/messages")

    assert response.status_code == 200
    data = response.json()
    assert len(data["messages"]) == 2
    assert data["messages"][0]["role"] == "user"
    assert data["messages"][1]["content"].startswith("AKS")
