# KnowledgeOS — Phase 1: Final Architecture

## Architecture Diagram

> Reference diagram used for this version:
>
> `ChatGPT Image Jun 1, 2026 at 12_20_46 PM.png`

---

# Phase 1 Objective

Build a scalable ingestion, knowledge preparation, and indexing platform that ends with a fully searchable Knowledge Base ready for Phase 2 Retrieval & Answering.

---

# Finalized Decisions

| Component | Decision |
|------------|------------|
| Chunking Strategy | Recursive Chunking |
| Chunk Size | 800 Tokens |
| Chunk Overlap | 100 Tokens |
| Embedding Model | bge-small-en-v1.5 |
| Vector DB | Qdrant |
| BM25 Engine | Typesense |
| Metadata DB | MongoDB |
| Object Storage | MinIO |
| Queue System | Redis + Celery |
| Audio Transcription | Whisper |
| Image Processing | OCR + Vision Model |

---

# Complete Process Flow

Create Project
↓
Auto Create Internal Collection
↓
Upload Files
↓
Generate SHA256 Hash
↓
Store Original File (MinIO)
↓
Store Metadata (MongoDB)
↓
User Clicks Process Files
↓
Hash Lookup & Duplicate Check

YES → Reuse Existing Processed Data

NO → Queue Router

Document Queue
Vision Queue
Audio/Video Queue

↓

Celery Workers

↓

Document Pipeline
Image Pipeline
Audio Pipeline
Video Pipeline

↓

Normalized Content

↓

Metadata Extraction

↓

Structure Extraction

↓

Recursive Chunking
(800 Tokens / 100 Overlap)

↓

Metadata Enrichment

↓

Parent Child Mapping

Project → Document → Section → Chunk

↓

Parallel Index Creation

Branch A:
Embeddings → bge-small-en-v1.5 → Qdrant

Branch B:
BM25 Index → Typesense

↓

Knowledge Base Ready

---

# Deliverables

- Original Files
- Extracted Content
- Metadata
- Structure Information
- Parent Child Relationships
- Vector Embeddings
- BM25 Index
- Searchable Knowledge Base
- Ready For Phase 2
