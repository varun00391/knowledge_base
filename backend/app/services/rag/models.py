"""Shared types for the Phase 2 RAG pipeline."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Citation:
    document_id: str
    document_name: str
    chunk_id: str
    source_type: str
    page: int | None = None
    section: str | None = None
    timestamp: str | None = None

    def to_display(self) -> str:
        parts = [f"Source: {self.document_name}"]
        if self.page is not None:
            parts.append(f"Page {self.page}")
        if self.section:
            parts.append(self.section)
        if self.timestamp:
            parts.append(f"Timestamp {self.timestamp}")
        return " | ".join(parts)

    def to_dict(self) -> dict[str, Any]:
        return {
            "document_id": self.document_id,
            "document_name": self.document_name,
            "chunk_id": self.chunk_id,
            "source_type": self.source_type,
            "page": self.page,
            "section": self.section,
            "timestamp": self.timestamp,
        }


@dataclass
class RetrievedChunk:
    chunk_id: str
    file_id: str
    project_id: str
    content: str
    score: float = 0.0
    rank: int = 0
    retriever: str = ""
    heading: str = ""
    page_number: int | None = None
    file_name: str = ""
    file_type: str = ""
    section_name: str = ""
    section_id: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def citation(self) -> Citation:
        source_type = self.file_type or "document"
        return Citation(
            document_id=self.file_id,
            document_name=self.file_name or "Unknown",
            chunk_id=self.chunk_id,
            source_type=source_type,
            page=self.page_number,
            section=self.section_name or self.heading or None,
        )


@dataclass
class QueryAnalysis:
    query: str
    query_type: str
    intent: str
    sub_queries: list[str] = field(default_factory=list)
    entities: list[str] = field(default_factory=list)
    confidence: float = 1.0


@dataclass
class RouterWeights:
    bm25: float = 0.25
    vector: float = 0.25
    parent: float = 0.20
    structure: float = 0.15
    vision: float = 0.15
    routing_method: str = "default"
    category: str = "semantic_qa"

    def active_retrievers(self) -> list[str]:
        weights = {
            "bm25": self.bm25,
            "vector": self.vector,
            "parent": self.parent,
            "structure": self.structure,
            "vision": self.vision,
        }
        return [name for name, w in weights.items() if w > 0.01]

    def to_dict(self) -> dict[str, float]:
        return {
            "bm25": self.bm25,
            "vector": self.vector,
            "parent": self.parent,
            "structure": self.structure,
            "vision": self.vision,
        }


@dataclass
class MetadataFilters:
    project_id: str
    file_ids: list[str] | None = None
    file_types: list[str] | None = None
    tags: list[str] | None = None


@dataclass
class ValidationResult:
    faithful: bool = True
    faithfulness_score: float = 1.0
    faithfulness_reason: str = ""
    complete: bool = True
    missing_topics: list[str] = field(default_factory=list)
    citation_valid: bool = True
    unsupported_claims: list[str] = field(default_factory=list)
    safe: bool = True
    safety_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "faithful": self.faithful,
            "faithfulness_score": self.faithfulness_score,
            "faithfulness_reason": self.faithfulness_reason,
            "complete": self.complete,
            "missing_topics": self.missing_topics,
            "citation_valid": self.citation_valid,
            "unsupported_claims": self.unsupported_claims,
            "safe": self.safe,
            "safety_flags": self.safety_flags,
        }


@dataclass
class RAGResponse:
    answer: str
    citations: list[Citation]
    sources: list[dict[str, Any]]
    validation: ValidationResult | None = None
    query_analysis: QueryAnalysis | None = None
    router_weights: RouterWeights | None = None
    chunks_used: int = 0
