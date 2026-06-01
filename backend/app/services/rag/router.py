"""Hybrid query router: rule engine first, LLM fallback."""

import json

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.services.llm.factory import get_llm_provider
from app.services.llm.openai_compatible import parse_json_response
from app.services.rag.models import QueryAnalysis, RouterWeights

logger = get_logger(__name__)

_WEIGHT_PRESETS: dict[str, RouterWeights] = {
    "exact_lookup": RouterWeights(
        bm25=0.70, vector=0.10, structure=0.10, parent=0.10, vision=0.0,
        category="exact_lookup", routing_method="rule",
    ),
    "semantic_qa": RouterWeights(
        vector=0.60, parent=0.20, structure=0.10, bm25=0.10, vision=0.0,
        category="semantic_qa", routing_method="rule",
    ),
    "section": RouterWeights(
        structure=0.50, parent=0.20, vector=0.20, bm25=0.10, vision=0.0,
        category="section", routing_method="rule",
    ),
    "visual": RouterWeights(
        vision=0.50, structure=0.20, vector=0.20, bm25=0.10, parent=0.0,
        category="visual", routing_method="rule",
    ),
    "comparison": RouterWeights(
        vector=0.40, parent=0.30, structure=0.20, bm25=0.10, vision=0.0,
        category="comparison", routing_method="rule",
    ),
    "summarization": RouterWeights(
        vector=0.45, parent=0.35, structure=0.10, bm25=0.10, vision=0.0,
        category="summarization", routing_method="rule",
    ),
    "analytics": RouterWeights(
        bm25=0.35, vector=0.35, structure=0.20, parent=0.10, vision=0.0,
        category="analytics", routing_method="rule",
    ),
}


async def route_query(analysis: QueryAnalysis) -> RouterWeights:
    rule_weights, confident = _rule_route(analysis)
    if confident:
        return rule_weights

    if settings.rag_enable_llm_router and _has_llm_key():
        try:
            return await _llm_route(analysis)
        except Exception:
            logger.warning("LLM router failed, using rule fallback", exc_info=True)

    return rule_weights


def _rule_route(analysis: QueryAnalysis) -> tuple[RouterWeights, bool]:
    if analysis.query_type == "lookup":
        return _WEIGHT_PRESETS["exact_lookup"], True
    if analysis.query_type == "comparison":
        return _WEIGHT_PRESETS["comparison"], True
    if analysis.query_type == "summarization":
        return _WEIGHT_PRESETS["summarization"], True
    if analysis.query_type == "analytics":
        return _WEIGHT_PRESETS["analytics"], True

    q_lower = analysis.query.lower()
    if any(kw in q_lower for kw in ("figure", "diagram", "drawing", "image", "chart")):
        return _WEIGHT_PRESETS["visual"], True
    if any(kw in q_lower for kw in ("section", "table", "chapter", "appendix")):
        return _WEIGHT_PRESETS["section"], True

    if analysis.confidence >= 0.8 and analysis.query_type == "document_qa":
        return _WEIGHT_PRESETS["semantic_qa"], True

    return _WEIGHT_PRESETS["semantic_qa"], analysis.confidence >= 0.85


def _has_llm_key() -> bool:
    from app.services.rag.query_analysis import _has_llm_key as check

    return check()


async def _llm_route(analysis: QueryAnalysis) -> RouterWeights:
    llm = get_llm_provider()
    prompt = f"""Assign retriever weights for this query. Weights must sum to 1.0.

Query: {analysis.query}
Type: {analysis.query_type}
Intent: {analysis.intent}

Retrievers: bm25, vector, parent, structure, vision

Return JSON:
{{
  "bm25": 0.0,
  "vector": 0.0,
  "parent": 0.0,
  "structure": 0.0,
  "vision": 0.0,
  "category": "semantic_qa"
}}"""
    raw = await llm.complete_json(
        prompt,
        system="You route RAG queries. Return valid JSON with weights summing to 1.",
        temperature=0.0,
        max_tokens=256,
    )
    data = parse_json_response(raw)
    weights = RouterWeights(
        bm25=float(data.get("bm25", 0.2)),
        vector=float(data.get("vector", 0.4)),
        parent=float(data.get("parent", 0.2)),
        structure=float(data.get("structure", 0.1)),
        vision=float(data.get("vision", 0.1)),
        category=data.get("category", "llm"),
        routing_method="llm",
    )
    return _normalize_weights(weights)


def _normalize_weights(weights: RouterWeights) -> RouterWeights:
    values = weights.to_dict()
    total = sum(values.values()) or 1.0
    normalized = {k: v / total for k, v in values.items()}
    return RouterWeights(
        bm25=normalized["bm25"],
        vector=normalized["vector"],
        parent=normalized["parent"],
        structure=normalized["structure"],
        vision=normalized["vision"],
        category=weights.category,
        routing_method=weights.routing_method,
    )
