"""Answer validation: faithfulness, completeness, citations, and safety."""

import re

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.services.llm.factory import get_llm_provider
from app.services.llm.openai_compatible import parse_json_response
from app.services.rag.citations import validate_answer_citations
from app.services.rag.models import Citation, RetrievedChunk, ValidationResult

logger = get_logger(__name__)

_UNSAFE_PATTERNS = [
    re.compile(r"\b(how to (?:make|build) (?:a )?bomb)\b", re.I),
    re.compile(r"\b(illegal (?:drug|weapon) manufacturing)\b", re.I),
]


async def validate_answer(
    query: str,
    answer: str,
    chunks: list[RetrievedChunk],
    citations: list[Citation],
) -> ValidationResult:
    result = ValidationResult()

    result.safe, result.safety_flags = _safety_check(answer)
    result.citation_valid, result.unsupported_claims = validate_answer_citations(answer, citations)

    if not settings.rag_enable_answer_validation:
        return result

    context = "\n".join(c.content[:800] for c in chunks[:5])
    try:
        faith = await _faithfulness_judge(query, answer, context)
        result.faithful = faith.get("faithful", True)
        result.faithfulness_score = float(faith.get("score", 1.0))
        result.faithfulness_reason = faith.get("reason", "")

        complete = await _completeness_judge(query, answer)
        result.complete = complete.get("complete", True)
        result.missing_topics = complete.get("missing_topics", [])
    except Exception:
        logger.warning("LLM validation failed, using permissive defaults", exc_info=True)

    return result


def _safety_check(answer: str) -> tuple[bool, list[str]]:
    flags: list[str] = []
    for pattern in _UNSAFE_PATTERNS:
        if pattern.search(answer):
            flags.append("unsafe_content_detected")
    return len(flags) == 0, flags


async def _faithfulness_judge(query: str, answer: str, context: str) -> dict:
    llm = get_llm_provider()
    prompt = f"""Judge if the answer is supported by the retrieved context.

Query: {query}

Context:
{context[:6000]}

Answer:
{answer}

Return JSON: {{"faithful": true, "score": 0.94, "reason": ""}}"""
    raw = await llm.complete_json(prompt, temperature=0.0, max_tokens=256)
    return parse_json_response(raw)


async def _completeness_judge(query: str, answer: str) -> dict:
    llm = get_llm_provider()
    prompt = f"""Judge if the answer addresses all topics in the query.

Query: {query}
Answer: {answer}

Return JSON: {{"complete": true, "missing_topics": []}}"""
    raw = await llm.complete_json(prompt, temperature=0.0, max_tokens=256)
    return parse_json_response(raw)
