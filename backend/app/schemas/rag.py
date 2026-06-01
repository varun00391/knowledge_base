from typing import Any

from pydantic import BaseModel, Field


class QueryFilters(BaseModel):
    file_ids: list[str] | None = None
    file_types: list[str] | None = None
    tags: list[str] | None = None


class ProjectQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=4000)
    filters: QueryFilters | None = None


class CitationResponse(BaseModel):
    document_id: str
    document_name: str
    chunk_id: str
    source_type: str
    page: int | None = None
    section: str | None = None
    timestamp: str | None = None
    display: str | None = None


class SourceResponse(BaseModel):
    filename: str
    page: int | None = None
    section: str | None = None
    chunk_id: str | None = None
    display: str | None = None


class ValidationResponse(BaseModel):
    faithful: bool = True
    faithfulness_score: float = 1.0
    faithfulness_reason: str = ""
    complete: bool = True
    missing_topics: list[str] = Field(default_factory=list)
    citation_valid: bool = True
    unsupported_claims: list[str] = Field(default_factory=list)
    safe: bool = True
    safety_flags: list[str] = Field(default_factory=list)


class QueryAnalysisResponse(BaseModel):
    query_type: str
    intent: str
    sub_queries: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    confidence: float = 1.0


class RouterWeightsResponse(BaseModel):
    bm25: float
    vector: float
    parent: float
    structure: float
    vision: float
    category: str = ""
    routing_method: str = ""


class ProjectQueryResponse(BaseModel):
    answer: str
    citations: list[CitationResponse]
    sources: list[SourceResponse]
    validation: ValidationResponse | None = None
    query_analysis: QueryAnalysisResponse | None = None
    router_weights: RouterWeightsResponse | None = None
    chunks_used: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)
