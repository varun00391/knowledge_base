from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.api.dependencies.db import get_db
from app.schemas.rag import (
    CitationResponse,
    ProjectQueryRequest,
    ProjectQueryResponse,
    QueryAnalysisResponse,
    RouterWeightsResponse,
    SourceResponse,
    ValidationResponse,
)
from app.services.chat_service import ChatService
from app.services.rag.pipeline import RAGPipeline

router = APIRouter(prefix="/api/v1/projects", tags=["query"])


@router.post("/{project_id}/query", response_model=ProjectQueryResponse)
async def query_project(
    project_id: str,
    payload: ProjectQueryRequest,
    db: AsyncIOMotorDatabase = Depends(get_db),
) -> ProjectQueryResponse:
    chat_service = ChatService(db)
    await chat_service.save_message(project_id, "user", payload.query)

    filters = payload.filters
    pipeline = RAGPipeline(db)
    try:
        result = await pipeline.query(
            project_id,
            payload.query,
            file_ids=filters.file_ids if filters else None,
            file_types=filters.file_types if filters else None,
            tags=filters.tags if filters else None,
        )
    except Exception as exc:
        error_answer = f"Sorry, I could not process your question. {exc}"
        await chat_service.save_message(project_id, "assistant", error_answer)
        raise

    sources = result.sources
    await chat_service.save_message(
        project_id,
        "assistant",
        result.answer,
        sources=sources,
    )

    citations = [
        CitationResponse(
            **c.to_dict(),
            display=c.to_display(),
        )
        for c in result.citations
    ]

    validation = None
    if result.validation:
        validation = ValidationResponse(**result.validation.to_dict())

    query_analysis = None
    if result.query_analysis:
        query_analysis = QueryAnalysisResponse(
            query_type=result.query_analysis.query_type,
            intent=result.query_analysis.intent,
            sub_queries=result.query_analysis.sub_queries,
            entities=result.query_analysis.entities,
            confidence=result.query_analysis.confidence,
        )

    router_weights = None
    if result.router_weights:
        router_weights = RouterWeightsResponse(
            bm25=result.router_weights.bm25,
            vector=result.router_weights.vector,
            parent=result.router_weights.parent,
            structure=result.router_weights.structure,
            vision=result.router_weights.vision,
            category=result.router_weights.category,
            routing_method=result.router_weights.routing_method,
        )

    return ProjectQueryResponse(
        answer=result.answer,
        citations=citations,
        sources=[SourceResponse(**s) for s in result.sources],
        validation=validation,
        query_analysis=query_analysis,
        router_weights=router_weights,
        chunks_used=result.chunks_used,
        metadata={"project_id": project_id},
    )
