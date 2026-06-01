"""Weighted Reciprocal Rank Fusion across retriever result lists."""

from app.core.config.settings import settings
from app.services.rag.models import RetrievedChunk, RouterWeights


def weighted_rrf_fusion(
    results_by_retriever: dict[str, list[RetrievedChunk]],
    weights: RouterWeights,
    *,
    k: int | None = None,
) -> list[RetrievedChunk]:
    k = k or settings.rag_rrf_k
    weight_map = weights.to_dict()
    scores: dict[str, float] = {}
    chunk_map: dict[str, RetrievedChunk] = {}

    for retriever, chunks in results_by_retriever.items():
        weight = weight_map.get(retriever, 0.0)
        if weight <= 0:
            continue
        for rank, chunk in enumerate(chunks, start=1):
            chunk_id = chunk.chunk_id
            scores[chunk_id] = scores.get(chunk_id, 0.0) + weight * (1.0 / (k + rank))
            if chunk_id not in chunk_map:
                chunk_map[chunk_id] = chunk
            chunk_map[chunk_id].retriever = retriever if not chunk_map[chunk_id].retriever else chunk_map[chunk_id].retriever

    fused = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    output: list[RetrievedChunk] = []
    for rank, (chunk_id, score) in enumerate(fused, start=1):
        chunk = chunk_map[chunk_id]
        chunk.score = score
        chunk.rank = rank
        output.append(chunk)

    return output
