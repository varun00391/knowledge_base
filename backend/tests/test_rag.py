import pytest

from app.services.rag.fusion import weighted_rrf_fusion
from app.services.rag.models import QueryAnalysis, RetrievedChunk, RouterWeights
from app.services.rag.query_analysis import analyze_query
from app.services.rag.router import route_query


def _chunk(chunk_id: str, retriever: str = "vector") -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=chunk_id,
        file_id="file-1",
        project_id="proj-1",
        content=f"content for {chunk_id}",
        retriever=retriever,
        file_name="doc.pdf",
    )


@pytest.mark.asyncio
async def test_analyze_lookup_query():
    result = await analyze_query("Find invoice INV-12345", use_llm=False)
    assert result.query_type == "lookup"
    assert result.intent == "find"


@pytest.mark.asyncio
async def test_analyze_comparison_query():
    result = await analyze_query("Compare Azure and AWS pricing", use_llm=False)
    assert result.query_type == "comparison"
    assert result.intent == "compare"
    assert len(result.sub_queries) >= 2


@pytest.mark.asyncio
async def test_rule_router_lookup():
    analysis = QueryAnalysis(
        query="invoice DOC-99",
        query_type="lookup",
        intent="find",
        confidence=0.95,
    )
    weights = await route_query(analysis)
    assert weights.bm25 >= 0.6
    assert weights.category == "exact_lookup"


def test_weighted_rrf_fusion_orders_by_combined_score():
    weights = RouterWeights(vector=0.6, bm25=0.4, parent=0.0, structure=0.0, vision=0.0)
    results = {
        "vector": [_chunk("a"), _chunk("b")],
        "bm25": [_chunk("b"), _chunk("c")],
    }
    fused = weighted_rrf_fusion(results, weights, k=60)
    assert fused[0].chunk_id == "b"
    assert {c.chunk_id for c in fused} == {"a", "b", "c"}
