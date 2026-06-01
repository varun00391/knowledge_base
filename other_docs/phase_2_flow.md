# Phase 2 Status & Decisions

## Objective of Phase 2

Phase 2 focuses on building an enterprise-grade Retrieval-Augmented Generation (RAG) pipeline capable of retrieving accurate information from multimodal knowledge sources and providing trustworthy answers with citations.

The primary goals are:

* Improve retrieval accuracy
* Reduce hallucinations
* Support multimodal content
* Improve answer grounding
* Enable scalable enterprise search
* Build a foundation for future agentic workflows

---

# Phase 2 Decisions Finalized

The following architectural decisions have been finalized and approved for implementation.

---

## Retrieval Architecture

KnowledgeOS will use a Hybrid Retrieval Architecture instead of relying solely on vector search.

### Supported Retrieval Methods

1. BM25 Retrieval
2. Vector Retrieval
3. Parent Retrieval
4. Structure Retrieval
5. Vision Retrieval
6. Graph Retrieval (Optional / Future Expansion)

Purpose:

* Keyword matching
* Semantic matching
* Structural understanding
* Visual understanding
* Relationship discovery

---

## Query Analysis Layer

A dedicated Query Analysis stage will execute before retrieval.

### Components

#### Query Classification

Determine query category:

* Search
* QA
* Comparison
* Summarization
* Analytics

#### Intent Detection

Determine user objective.

Examples:

* Find
* Explain
* Compare
* Summarize

#### Query Decomposition

Complex questions will be decomposed into multiple subqueries.

#### Entity Extraction

Extract:

* Product names
* Invoice IDs
* Part numbers
* Organizations
* Dates
* Projects

Purpose:

Improve retrieval precision.

---

## Query Router

A dedicated Query Router will determine retrieval strategy.

Responsibilities:

### Retriever Selection

Select which retrievers should participate.

Example:

```text
Run:
BM25
Vector
Structure

Skip:
Vision
Graph
```

### Weight Assignment

Assign importance weights to retrievers.

Example:

```json
{
  "bm25": 0.50,
  "vector": 0.20,
  "structure": 0.20,
  "parent": 0.10
}
```

Purpose:

Enable query-aware retrieval.

---

## Metadata Filtering

Metadata filtering will occur before retrieval.

Supported metadata:

* Collection
* Tags
* Owner
* File Type
* Date
* Source
* Permissions

Purpose:

Reduce search space and improve retrieval speed.

---

## Parallel Retrieval

Selected retrievers will execute simultaneously.

Supported retrievers:

* BM25 Retrieval
* Vector Retrieval
* Parent Retrieval
* Structure Retrieval
* Vision Retrieval
* Graph Retrieval (Optional)

Purpose:

Improve recall and retrieval coverage.

---

## Weighted RRF Fusion

KnowledgeOS will use Weighted Reciprocal Rank Fusion (Weighted RRF).

Decision:

Weighted RRF replaces standard RRF.

Reason:

The Query Router assigns retriever importance weights and those weights should directly influence retrieval ranking.

Formula:

Score = Σ Weight × (1 / (k + Rank))

Benefits:

* Query-aware ranking
* Better hybrid retrieval performance
* Better retrieval precision

---

## Cross Encoder Reranker

A Cross Encoder Reranker will evaluate:

Question + Retrieved Chunk

Responsibilities:

* Score chunk relevance
* Remove weak matches
* Reorder retrieval results

Purpose:

Improve retrieval precision before context creation.

---

## Top-K Chunk Selection

Only highest-ranked chunks will proceed.

Purpose:

* Reduce noise
* Improve LLM context quality

---

## Contextual Compression

Retrieved chunks will be compressed before reaching the LLM.

Objectives:

* Remove duplicate content
* Remove irrelevant information
* Reduce token consumption

Purpose:

Optimize context quality and reduce cost.

Implementation details remain pending.

---

## Citation Validation

A citation validation layer will verify:

* Source existence
* Chunk-source mapping
* Citation consistency

Purpose:

Improve trustworthiness and answer traceability.

---

## Context Assembly

Context Assembly is the final prompt-building stage before LLM execution.

Responsibilities:

* Organize retrieved chunks
* Preserve structure
* Manage token budget
* Group related information
* Build final context package

Output:

```text
System Instructions

Retrieved Context

Source References

User Question
```

Purpose:

Create the final context consumed by the LLM.

---

## LLM Answer Generation

The LLM generates answers using assembled context.

Input:

* User Question
* Retrieved Context
* Source References

Output:

* Draft Answer

---

## Answer Validation

A dedicated answer validation layer will run after generation.

Validation Categories:

### Faithfulness

Is answer supported by retrieved context?

### Completeness

Did answer fully address the question?

### Safety

Does answer meet safety requirements?

Purpose:

Reduce hallucinations and improve answer quality.

---

## Approved Retrieval Flow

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
(BM25, Vector, Parent, Structure, Vision, Graph)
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

# Phase 2 Items Still Pending

The following areas are not yet finalized and require design decisions before Phase 2 can be considered complete.

---

## 1. Query Router Implementation Strategy

Pending Decision:

Which routing mechanism should be used?

Options:

* Rule-Based Router
* LLM Router
* Hybrid Router

Current Recommendation:

Hybrid Router

Reason:

Combines deterministic rules with LLM flexibility.

---

## 2. Contextual Compression Design

Pending Decision:

How compression should be performed.

Potential Layers:

### Layer 1

Deduplication

### Layer 2

Irrelevant sentence removal

### Layer 3

Optional LLM-based summarization

---

## 3. Citation Architecture

Pending Decision:

Standard citation format.

Needs support for:

* PDF citations
* Table citations
* Image citations
* Diagram citations
* Video citations

---

## 4. Answer Validation Architecture

Pending Decision:

Implementation strategy for:

* Faithfulness Validation
* Completeness Validation
* Hallucination Detection
* Citation Verification

---

## 5. Knowledge Graph Design

Pending Decision:

Graph schema and storage.

Needs definition of:

* Nodes
* Relationships
* Storage Technology

Potential Technologies:

* Neo4j
* Memgraph
* FalkorDB

---

## 6. Retrieval Evaluation Framework

Pending Decision:

How retrieval quality will be measured.

Metrics:

* Recall@K
* MRR
* NDCG
* Faithfulness
* Citation Accuracy
* Answer Accuracy

---

# Out of Scope for Phase 2

The following are planned for future phases.

### Memory Layer

* User Memory
* Workspace Memory
* Long-Term Memory

### Multi-Agent Architecture

* Query Agent
* Retrieval Agent
* Validation Agent
* Research Agent

### Prompt Guardrails

Additional guardrail layers may be introduced in future versions after Retrieval V2 is stabilized.
