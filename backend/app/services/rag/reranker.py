"""Cross-encoder reranking for retrieved chunks."""

from functools import lru_cache
from typing import Any

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.services.rag.models import RetrievedChunk

logger = get_logger(__name__)


@lru_cache
def _get_cross_encoder() -> Any:
    from sentence_transformers import CrossEncoder

    logger.info("Loading cross-encoder reranker: %s", settings.reranker_model)
    return CrossEncoder(settings.reranker_model, max_length=512)


def rerank_chunks(
    query: str,
    chunks: list[RetrievedChunk],
    *,
    top_k: int | None = None,
) -> list[RetrievedChunk]:
    top_k = top_k or settings.rag_rerank_top_k
    if not chunks:
        return []

    if not settings.rag_cross_encoder_enabled or len(chunks) <= top_k:
        return chunks[:top_k]

    try:
        model = _get_cross_encoder()
        pairs = [(query, chunk.content[:2000]) for chunk in chunks]
        scores = model.predict(pairs)

        scored = list(zip(chunks, scores))
        scored.sort(key=lambda x: float(x[1]), reverse=True)

        output: list[RetrievedChunk] = []
        for rank, (chunk, score) in enumerate(scored[:top_k], start=1):
            chunk.score = float(score)
            chunk.rank = rank
            output.append(chunk)
        return output
    except Exception:
        logger.warning("Cross-encoder reranking failed, using RRF order", exc_info=True)
        return chunks[:top_k]
