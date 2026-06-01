# KnowledgeOS - Phase 2 Architecture (Finalized Design)

## Phase 2 Objective

Phase 2 focuses on building a production-grade Hybrid RAG Retrieval and Answering System capable of retrieving information from multimodal knowledge sources and generating trustworthy, citation-backed answers.

Primary goals:

* High retrieval accuracy
* Low hallucination rate
* Support multimodal content
* Strong citation support
* Enterprise-grade retrieval architecture
* Scalable foundation for future enhancements

---

# Phase 2 Architecture Overview

```text
User Query
            ↓

Query Analysis
            ↓

Query Router
(Retriever Selection + Weight Assignment)
            ↓

Metadata Filtering
            ↓

Parallel Retrieval
(BM25, Vector, Parent, Structure, Vision)
            ↓

Weighted RRF Fusion
            ↓

Cross Encoder Reranker
            ↓

Top-K Chunks
            ↓

Contextual Compression
            ↓

Citation Validation
            ↓

Context Assembly
            ↓

LLM Answer Generation
            ↓

Answer Validation
            ↓

Final Response
```

---

# 1. Query Analysis Layer

Before retrieval begins, every query passes through Query Analysis.

## Query Classification

Determine query type:

* Search
* Document QA
* Comparison
* Summarization
* Lookup
* Analytics

---

## Intent Detection

Determine user objective.

Examples:

* Find
* Explain
* Compare
* Summarize
* Analyze

---

## Query Decomposition

Complex queries are broken into smaller searchable sub-queries.

Example:

Compare Azure and AWS pricing and security.

Decomposed into:

* Azure Pricing
* AWS Pricing
* Azure Security
* AWS Security

---

## Entity Extraction

Extract important entities.

Examples:

* Invoice IDs
* Product Names
* Companies
* Dates
* Projects
* Part Numbers

Purpose:

Improve retrieval accuracy and metadata filtering.

---

# 2. Hybrid Query Router

KnowledgeOS will use a Hybrid Router.

## Why Hybrid?

Combines:

* Rule-Based Routing
* LLM-Based Routing

Benefits:

* Fast
* Deterministic
* Cost Efficient
* Handles Complex Queries

---

## Router Flow

```text
Query
  ↓

Rule Engine

Can classify confidently?

YES
 ↓
Rule-Based Routing

NO
 ↓
LLM Router
```

---

## Rule Category: Exact Lookup

Examples:

* Invoice Number
* Document ID
* Part Number

Weights:

```json
{
  "bm25": 0.70,
  "vector": 0.10,
  "structure": 0.10,
  "parent": 0.10
}
```

---

## Rule Category: Semantic QA

Examples:

* Explain machine failure causes
* Describe cooling system

Weights:

```json
{
  "vector": 0.60,
  "parent": 0.20,
  "structure": 0.10,
  "bm25": 0.10
}
```

---

## Rule Category: Section Queries

Examples:

* Explain section 4.2
* What does table 5 contain?

Weights:

```json
{
  "structure": 0.50,
  "parent": 0.20,
  "vector": 0.20,
  "bm25": 0.10
}
```

---

## Rule Category: Visual Queries

Examples:

* Explain figure 2
* Show dimensions in drawing

Weights:

```json
{
  "vision": 0.50,
  "structure": 0.20,
  "vector": 0.20,
  "bm25": 0.10
}
```

---

## Rule Category: Comparison Queries

Examples:

* Compare Contract A and Contract B
* Compare Azure and AWS

Weights:

```json
{
  "vector": 0.40,
  "parent": 0.30,
  "structure": 0.20,
  "bm25": 0.10
}
```

---

# 3. Metadata Filtering

Before retrieval, documents are filtered using metadata.

Supported Metadata:

* Collection
* Tags
* File Type
* Source
* Owner
* Created Date
* Modified Date
* Permissions

Purpose:

* Reduce search space
* Improve retrieval speed
* Improve retrieval precision

---

# 4. Parallel Retrieval Layer

Multiple retrievers run simultaneously.

---

## BM25 Retrieval

Used for:

* Exact matches
* Invoice IDs
* Product IDs
* Keywords

---

## Vector Retrieval

Used for:

* Semantic search
* Meaning-based matching

---

## Parent Retrieval

Returns parent sections surrounding retrieved chunks.

Purpose:

Preserve context.

---

## Structure Retrieval

Uses:

* Sections
* Headings
* Tables
* Figures
* Diagrams

Purpose:

Understand document hierarchy.

---

## Vision Retrieval

Supports:

* Images
* Engineering Drawings
* Diagrams
* Charts
* Screenshots

Purpose:

Multimodal retrieval.

---

# 5. Weighted RRF Fusion

KnowledgeOS will use Weighted Reciprocal Rank Fusion.

Purpose:

Combine retrieval results using Query Router weights.

Formula:

```text
Score = Σ Weight × (1 / (k + Rank))
```

Where:

* Weight = Router Weight
* Rank = Retriever Rank
* k = Smoothing Constant

Benefits:

* Query-aware retrieval ranking
* Better hybrid retrieval performance

---

# 6. Cross Encoder Reranker

Input:

Question + Retrieved Chunk

Responsibilities:

* Relevance scoring
* Noise reduction
* Precision improvement

Output:

Re-ranked chunk list.

---

# 7. Top-K Selection

Only highest ranked chunks continue.

Purpose:

* Remove weak matches
* Reduce token consumption

---

# 8. Contextual Compression

Purpose:

Optimize retrieved context before LLM generation.

---

## Layer 1 (Mandatory)

Deduplication

Remove duplicate information.

---

## Layer 2 (Mandatory)

Irrelevant Content Removal

Keep only information related to the query.

---

## Layer 3 (Conditional)

LLM Compression / Summarization

Apply only when context exceeds token budget.

Example:

```text
Retrieved Context = 15000 Tokens
LLM Limit = 8000 Tokens
```

Compress before generation.

---

# 9. Citation Validation

Validate retrieved sources before answer generation.

Checks:

* Source Exists
* Chunk Mapping Valid
* Citation Consistency

Purpose:

Improve trustworthiness.

---

# 10. Citation Schema

Standard Citation Format:

## PDF

```text
[Source: Contract_2024.pdf | Page 17 | Warranty Terms]
```

---

## Table

```text
[Source: Contract_2024.pdf | Page 17 | Table 4]
```

---

## Figure

```text
[Source: Drawing_A101.pdf | Page 3 | Figure 2]
```

---

## Image

```text
[Source: Equipment_Image.png]
```

---

## Video

```text
[Source: Training_Video.mp4 | Timestamp 12:35]
```

---

## Internal Citation Object

```json
{
  "document_id": "doc_123",
  "document_name": "Contract_2024.pdf",
  "page": 17,
  "section": "Warranty Terms",
  "chunk_id": "chunk_456",
  "source_type": "pdf"
}
```

---

# 11. Context Assembly

Context Assembly is the final prompt-building stage.

Responsibilities:

* Organize retrieved chunks
* Preserve structure
* Manage token budget
* Group related content
* Build final LLM context

Output:

```text
System Instructions

Retrieved Context

Source References

User Question
```

---

# 12. LLM Answer Generation

Input:

* User Query
* Retrieved Context
* Citations

Output:

* Draft Answer

---

# 13. Answer Validation

Answer validation occurs before returning results.

---

## Faithfulness Validation

Method:

LLM-as-Judge

Question:

"Is the answer supported by retrieved context?"

Output:

```json
{
  "faithful": true,
  "score": 0.94,
  "reason": ""
}
```

---

## Completeness Validation

Method:

LLM-as-Judge

Question:

"Did the answer address all requested topics?"

Output:

```json
{
  "complete": true,
  "missing_topics": []
}
```

---

## Citation Validation

Method:

Rule-Based

Question:

"Does every major claim have supporting evidence?"

Output:

```json
{
  "citation_valid": true,
  "unsupported_claims": []
}
```

---

## Safety Validation

Method:

Moderation Layer

Options:

* OpenAI Moderation
* Azure Content Safety

Purpose:

Detect unsafe content.

---

# Final Approved Technology Decisions

## Retrieval

* BM25
* Vector Retrieval
* Parent Retrieval
* Structure Retrieval
* Vision Retrieval

---

## Routing

* Hybrid Router
* Rule Engine First
* LLM Router Fallback

---

## Fusion

* Weighted RRF

---

## Ranking

* Cross Encoder Reranker

---

## Compression

* Deduplication
* Irrelevant Content Removal
* Conditional LLM Compression

---

## Citations

* Standard Citation Schema

---

## Validation

* Faithfulness → LLM Judge
* Completeness → LLM Judge
* Citation Validation → Rule-Based
* Safety Validation → Moderation Layer

---

# Deferred To Future Phases

The following are intentionally excluded from Phase 2:

* Knowledge Graph
* Graph Retrieval
* Evaluation Dataset
* Retrieval Benchmarking
* Agent Memory
* Multi-Agent Architecture
* Prompt Guardrails

These will be evaluated in future phases after the Retrieval V2 architecture is implemented and stabilized.
