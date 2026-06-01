from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.services.rag.models import Citation, RAGResponse, ValidationResult


@pytest.mark.asyncio
async def test_query_project_endpoint():
    mock_response = RAGResponse(
        answer="Azure Kubernetes Service (AKS) is a managed Kubernetes offering.",
        citations=[
            Citation(
                document_id="file-1",
                document_name="AKS_Guide.pdf",
                chunk_id="chunk-1",
                source_type="pdf",
                page=12,
                section="Overview",
            )
        ],
        sources=[{
            "filename": "AKS_Guide.pdf",
            "page": 12,
            "section": "Overview",
            "display": "Source: AKS_Guide.pdf | Page 12 | Overview",
        }],
        validation=ValidationResult(),
        chunks_used=2,
    )

    with patch(
        "app.api.routes.query.RAGPipeline.query",
        new=AsyncMock(return_value=mock_response),
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/projects/proj-123/query",
                json={"query": "What is AKS?"},
            )

    assert response.status_code == 200
    data = response.json()
    assert "AKS" in data["answer"]
    assert data["sources"][0]["filename"] == "AKS_Guide.pdf"
    assert data["chunks_used"] == 2
