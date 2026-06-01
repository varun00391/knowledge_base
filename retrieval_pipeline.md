# Retrieval Flow - Version 2 (KnowledgeOS)

## Overview

The Retrieval Flow is responsible for finding the most relevant information from the KnowledgeOS repository and providing high-quality context to the LLM for answer generation.

Unlike traditional RAG systems that rely primarily on vector search, KnowledgeOS uses a multi-stage hybrid retrieval pipeline combining keyword, semantic, structural, visual, and relationship-based retrieval methods.

The primary goals are:

* Improve retrieval accuracy
* Reduce hallucinations
* Improve citation quality
* Support multiple content types (documents, images, tables, diagrams, drawings, videos)
* Scale to large enterprise knowledge bases

---

# Retrieval Flow

```text
User Query
            ↓

Query Analysis
            ↓

Query Router
            ↓

Metadata Filtering
            ↓

Parallel Retrieval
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

# 1. User Query

The process begins when a user submits a question.

Example:

"What is the warranty period of the Siemens motor shown in drawing A-101?"

---

# 2. Query Analysis

The query is analyzed before retrieval begins.

### Query Classification

Determines the type of query.

Examples:

* Document QA
* Search
* Comparison
* Summarization
* Lookup
* Analytics

### Intent Detection

Identifies the user's objective.

Examples:

* Find information
* Compare
* Explain
* Summarize

### Query Decomposition

Complex questions are broken into smaller searchable queries.

Example:

Compare Azure and AWS pricing and security.

Decomposed into:

* Azure Pricing
* AWS Pricing
* Azure Security
* AWS Security

### Entity Extraction

Important entities are extracted.

Examples:

* Product names
* Invoice numbers
* Part numbers
* Companies
* Dates
* People

---

# 3. Query Router

The Query Router decides:

1. Which retrievers should participate.
2. The importance (weight) of each retriever.

Example:

```json
{
  "bm25": 0.50,
  "vector": 0.20,
  "structure": 0.20,
  "parent": 0.10
}
```

The router uses information from Query Analysis to determine optimal retrieval strategy.

Examples:

### Exact Lookup Query

"Find invoice INV-10023"

Weights:

```json
{
  "bm25": 0.70,
  "vector": 0.10,
  "structure": 0.10,
  "parent": 0.10
}
```

### Semantic Query

"Explain causes of machine failure"

Weights:

```json
{
  "vector": 0.60,
  "bm25": 0.15,
  "structure": 0.10,
  "parent": 0.15
}
```

---

# 4. Metadata Filtering

Before retrieval begins, documents are filtered using metadata.

Supported metadata:

* Collection
* Source
* Owner
* Tags
* File Type
* Creation Date
* Modification Date
* Permissions

Purpose:

* Reduce search space
* Improve retrieval speed
* Improve retrieval precision

---

# 5. Parallel Retrieval

Multiple retrieval engines run simultaneously.

## BM25 Retrieval

Keyword-based retrieval.

Best for:

* Exact matches
* Invoice numbers
* Part numbers
* Product IDs

---

## Parent Retrieval

Returns parent document sections associated with retrieved chunks.

Purpose:

* Preserve context
* Avoid isolated chunk retrieval

---

## Structure Retrieval

Uses document structure information.

Supports:

* Headings
* Sections
* Tables
* Figures
* Diagrams

Particularly useful for:

* Research papers
* Manuals
* Engineering documents

---

## Vector Retrieval

Embedding-based semantic retrieval.

Best for:

* Meaning-based search
* Natural language questions
* Concept matching

---

## Graph Retrieval (Optional)

Knowledge graph retrieval.

Supports:

* Relationship discovery
* Connected entities
* Multi-hop reasoning

---

## Vision Retrieval

Retrieval from visual content.

Supports:

* Images
* Charts
* Tables
* Engineering drawings
* Screenshots
* Diagrams

---

# 6. Weighted RRF Fusion

Results from all retrievers are merged using Weighted Reciprocal Rank Fusion (Weighted RRF).

Standard RRF treats all retrievers equally.

KnowledgeOS uses Weighted RRF so that Query Router decisions influence final ranking.

Formula:

Score = Σ Weight × (1 / (k + Rank))

Where:

* Weight = importance assigned by Query Router
* Rank = retriever rank position
* k = smoothing constant

Benefits:

* Query-aware retrieval ranking
* Better retrieval precision
* Better use of hybrid retrieval methods

---

# 7. Cross Encoder Reranker

The reranker evaluates:

Question + Retrieved Chunk

Each chunk receives a relevance score.

Example:

```text
Chunk A = 0.96
Chunk B = 0.81
Chunk C = 0.43
```

Chunks are reordered based on relevance.

Purpose:

* Improve precision
* Remove weak matches

---

# 8. Top-K Selection

Only the highest-scoring chunks are retained.

Example:

Top 10 chunks

This becomes the candidate context set.

---

# 9. Contextual Compression

Redundant and low-value information is removed.

Operations:

* Deduplication
* Sentence filtering
* Context summarization

Benefits:

* Lower token usage
* Faster inference
* Better context quality

---

# 10. Citation Validation

Validates that retrieved information can be traced back to actual sources.

Checks:

* Source existence
* Chunk-source mapping
* Citation consistency

Purpose:

* Improve trustworthiness
* Prevent unsupported citations

---

# 11. Context Assembly

Context Assembly is the final prompt-building stage.

It transforms retrieved information into a structured context package for the LLM.

Responsibilities:

* Organize chunks by relevance
* Preserve document structure
* Manage token budget
* Group related information
* Construct final prompt context

Output:

```text
System Instructions

Retrieved Context

Source References

User Question
```

This assembled context is passed to the LLM.

---

# 12. LLM Answer Generation

The LLM generates an answer using only the assembled context.

Input:

* User Question
* Retrieved Context
* Sources

Output:

* Draft Answer

---

# 13. Answer Validation

The generated answer is validated before returning to the user.

Checks include:

### Faithfulness

Is the answer supported by retrieved context?

### Completeness

Did the answer address the full question?

### Safety

Does the response comply with safety requirements?

Purpose:

* Reduce hallucinations
* Improve reliability
* Improve answer quality

---

# 14. Final Response

The validated answer is returned to the user together with supporting citations and references.

---

# Key Design Principles

KnowledgeOS Retrieval V2 is built around five core principles:

1. Hybrid Retrieval

   * BM25 + Vector + Structure + Vision + Graph

2. Query-Aware Retrieval

   * Dynamic retriever weighting via Query Router

3. Multi-Stage Ranking

   * Weighted RRF + Cross Encoder Reranker

4. Context Optimization

   * Compression + Assembly

5. Trustworthy Answers

   * Citation Validation + Answer Validation

This architecture is designed to provide enterprise-grade retrieval quality while supporting multimodal knowledge bases at scale.
