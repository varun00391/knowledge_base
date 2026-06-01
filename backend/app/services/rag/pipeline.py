"""Phase 2 RAG pipeline orchestrator."""

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.services.rag.answer_generator import generate_answer
from app.services.rag.citations import build_citations, citations_to_sources, validate_citations
from app.services.rag.compression import compress_chunks
from app.services.rag.context_assembly import assemble_context
from app.services.rag.fusion import weighted_rrf_fusion
from app.services.rag.models import MetadataFilters, RAGResponse
from app.services.rag.query_analysis import analyze_query
from app.services.rag.retrievers import parallel_retrieve
from app.services.rag.reranker import rerank_chunks
from app.services.rag.router import route_query
from app.services.rag.validation import validate_answer

logger = get_logger(__name__)


class RAGPipeline:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._db = db

    async def query(
        self,
        project_id: str,
        query: str,
        *,
        file_ids: list[str] | None = None,
        file_types: list[str] | None = None,
        tags: list[str] | None = None,
    ) -> RAGResponse:
        logger.info("RAG query for project %s: %s", project_id, query[:100])

        analysis = await analyze_query(query)
        weights = await route_query(analysis)

        filters = MetadataFilters(
            project_id=project_id,
            file_ids=file_ids,
            file_types=file_types,
            tags=tags,
        )

        search_queries = analysis.sub_queries or [query]
        retrieval_results = await parallel_retrieve(
            self._db,
            search_queries,
            filters,
            weights.active_retrievers(),
        )

        if not any(retrieval_results.values()):
            return RAGResponse(
                answer=(
                    "I could not find relevant information in your knowledge base for this question. "
                    "Try uploading and processing more documents, or rephrase your question."
                ),
                citations=[],
                sources=[],
                query_analysis=analysis,
                router_weights=weights,
                chunks_used=0,
            )

        fused = weighted_rrf_fusion(retrieval_results, weights)
        fused = fused[: settings.rag_top_k]

        reranked = rerank_chunks(query, fused, top_k=settings.rag_rerank_top_k)

        compressed = await compress_chunks(query, reranked)

        citations_valid, citation_errors = await validate_citations(self._db, compressed)
        if not citations_valid:
            logger.warning("Citation validation issues: %s", citation_errors)

        citations = build_citations(compressed)
        system_prompt, user_prompt = assemble_context(query, compressed, citations)

        answer = await generate_answer(system_prompt, user_prompt)

        validation = await validate_answer(query, answer, compressed, citations)

        if not validation.safe:
            answer = "I cannot provide that response due to safety guidelines."

        return RAGResponse(
            answer=answer,
            citations=citations,
            sources=citations_to_sources(citations),
            validation=validation,
            query_analysis=analysis,
            router_weights=weights,
            chunks_used=len(compressed),
        )
