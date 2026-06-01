"""Query analysis: classification, intent, decomposition, and entity extraction."""

import re

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.services.llm.factory import get_llm_provider
from app.services.llm.openai_compatible import parse_json_response
from app.services.rag.models import QueryAnalysis

logger = get_logger(__name__)

_QUERY_TYPES = ("search", "document_qa", "comparison", "summarization", "lookup", "analytics")
_INTENTS = ("find", "explain", "compare", "summarize", "analyze")

_COMPARISON_RE = re.compile(
    r"\b(compare|versus|vs\.?|difference between|differences between)\b",
    re.I,
)
_SUMMARY_RE = re.compile(r"\b(summarize|summary|overview|tl;dr)\b", re.I)
_LOOKUP_RE = re.compile(
    r"\b(invoice|doc(?:ument)?\s*#?|part\s*#?|id\s*[:#]?|order\s*#)\s*[\w-]+",
    re.I,
)
_SECTION_RE = re.compile(
    r"\b(section|chapter|table|figure|appendix)\s*[\d.]+",
    re.I,
)
_VISUAL_RE = re.compile(
    r"\b(figure|diagram|drawing|image|chart|screenshot|photo)\b",
    re.I,
)
_ENTITY_RE = re.compile(
    r"\b(?:[A-Z]{2,}(?:\s+[A-Z][a-z]+)*|[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b"
    r"|(?:\d{4}-\d{2}-\d{2})"
    r"|(?:INV|PO|DOC|SKU|PN)[-_]?\w+",
)


async def analyze_query(query: str, *, use_llm: bool = True) -> QueryAnalysis:
    rule_result = _rule_based_analysis(query)
    if rule_result.confidence >= 0.85:
        return rule_result

    if use_llm and settings.rag_enable_llm_router and _has_llm_key():
        try:
            return await _llm_analysis(query, rule_result)
        except Exception:
            logger.warning("LLM query analysis failed, using rule-based result", exc_info=True)

    return rule_result


def _has_llm_key() -> bool:
    provider = (settings.llm_provider or "groq").lower()
    if provider == "ollama":
        return True
    return bool(
        settings.llm_api_key
        or settings.groq_api_key
        or settings.openai_api_key
        or settings.azure_openai_api_key
    )


def _rule_based_analysis(query: str) -> QueryAnalysis:
    q = query.strip()
    entities = _extract_entities(q)
    sub_queries = _decompose_rule(q)

    if _LOOKUP_RE.search(q):
        return QueryAnalysis(
            query=q,
            query_type="lookup",
            intent="find",
            sub_queries=sub_queries or [q],
            entities=entities,
            confidence=0.92,
        )

    if _VISUAL_RE.search(q):
        return QueryAnalysis(
            query=q,
            query_type="document_qa",
            intent="explain",
            sub_queries=sub_queries or [q],
            entities=entities,
            confidence=0.88,
        )

    if _SECTION_RE.search(q):
        return QueryAnalysis(
            query=q,
            query_type="document_qa",
            intent="explain",
            sub_queries=sub_queries or [q],
            entities=entities,
            confidence=0.86,
        )

    if _COMPARISON_RE.search(q):
        sub = sub_queries or _decompose_comparison(q)
        return QueryAnalysis(
            query=q,
            query_type="comparison",
            intent="compare",
            sub_queries=sub,
            entities=entities,
            confidence=0.9,
        )

    if _SUMMARY_RE.search(q):
        return QueryAnalysis(
            query=q,
            query_type="summarization",
            intent="summarize",
            sub_queries=[q],
            entities=entities,
            confidence=0.88,
        )

    if re.search(r"\b(how many|count|total|average|statistics|metrics)\b", q, re.I):
        return QueryAnalysis(
            query=q,
            query_type="analytics",
            intent="analyze",
            sub_queries=[q],
            entities=entities,
            confidence=0.82,
        )

    return QueryAnalysis(
        query=q,
        query_type="document_qa",
        intent="explain",
        sub_queries=sub_queries or [q],
        entities=entities,
        confidence=0.7,
    )


def _extract_entities(query: str) -> list[str]:
    found = _ENTITY_RE.findall(query)
    seen: set[str] = set()
    entities: list[str] = []
    for item in found:
        normalized = item.strip()
        if len(normalized) < 2 or normalized.lower() in seen:
            continue
        seen.add(normalized.lower())
        entities.append(normalized)
    return entities[:10]


def _decompose_rule(query: str) -> list[str]:
    if _COMPARISON_RE.search(query):
        return _decompose_comparison(query)
    parts = re.split(r"\s+(?:and|or|;\s*)\s+", query, flags=re.I)
    parts = [p.strip() for p in parts if len(p.strip()) > 8]
    return parts if len(parts) > 1 else []


def _decompose_comparison(query: str) -> list[str]:
    cleaned = re.sub(r"\b(compare|versus|vs\.?|difference between)\b", "", query, flags=re.I)
    parts = re.split(r"\s+and\s+|\s*,\s*|\s+with\s+", cleaned, flags=re.I)
    parts = [p.strip() for p in parts if len(p.strip()) > 2]
    if len(parts) >= 2:
        return [f"{p} details" for p in parts[:4]]
    return [query]


async def _llm_analysis(query: str, fallback: QueryAnalysis) -> QueryAnalysis:
    llm = get_llm_provider()
    prompt = f"""Analyze this knowledge-base query and return JSON only.

Query: {query}

Return:
{{
  "query_type": one of {_QUERY_TYPES},
  "intent": one of {_INTENTS},
  "sub_queries": ["..."],
  "entities": ["..."],
  "confidence": 0.0-1.0
}}"""
    raw = await llm.complete_json(
        prompt,
        system="You classify search queries for a RAG system. Respond with valid JSON only.",
        temperature=0.0,
        max_tokens=512,
    )
    data = parse_json_response(raw)
    return QueryAnalysis(
        query=query,
        query_type=data.get("query_type", fallback.query_type),
        intent=data.get("intent", fallback.intent),
        sub_queries=data.get("sub_queries") or fallback.sub_queries,
        entities=data.get("entities") or fallback.entities,
        confidence=float(data.get("confidence", 0.8)),
    )
