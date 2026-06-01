# KnowledgeOS — Phase 1: Ingestion, Knowledge Preparation & Indexing

## Phase 1 Objective

Build a scalable ingestion and knowledge preparation platform capable of:

- Project Management
- Multi-format File Upload
- Deduplication
- Asynchronous Processing
- Multimodal Content Extraction
- Knowledge Normalization
- Metadata Enrichment
- Parent-Child Mapping
- Embedding Generation
- BM25 Index Creation
- Searchable Knowledge Base Creation

At the end of Phase 1, the system should produce a fully searchable knowledge base that is ready for Retrieval and Answering in Phase 2.

---

# Technology Stack

| Component | Technology |
|------------|------------|
| Backend API | FastAPI |
| Metadata Database | MongoDB |
| Object Storage | MinIO |
| Message Broker | Redis |
| Background Workers | Celery |
| Vector Database | Qdrant |
| BM25 Search Engine | Typesense |
| Embedding Model | bge-small-en-v1.5 |
| Chunking Strategy | Recursive Chunking |
| Chunk Size | 800 Tokens |
| Chunk Overlap | 100 Tokens |
| Containerization | Docker Compose |

---

# Supported File Types

## Documents

- PDF
- DOCX
- DOC
- PPTX
- XLSX
- TXT
- Markdown

## Images

- PNG
- JPG
- JPEG
- WEBP
- TIFF

## Audio

- MP3
- WAV
- AAC
- M4A

## Video

- MP4
- MOV
- MKV
- AVI

---

# Phase 1 Processing Flow

```text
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
Status = Uploaded

User Clicks Process Files
      ↓
Hash Lookup
      ↓
Duplicate?

 YES → Reuse Existing Processed Data → Completed

 NO
 ↓
Queue Router
 ↓
Document Queue / Vision Queue / Audio-Video Queue
 ↓
Celery Workers
 ↓
Modality-Specific Processing
 ↓
Normalized Content
 ↓
Metadata Extraction
 ↓
Structure Extraction
 ↓
Recursive Chunking (800 Tokens / 100 Overlap)
 ↓
Metadata Enrichment
 ↓
Parent-Child Mapping
 ↓
Parallel Index Creation

 ├── Embeddings → bge-small-en-v1.5 → Qdrant
 └── BM25 Index → Typesense

 ↓
Knowledge Base Ready
```

---

# Modality Pipelines

## Document Pipeline

PDF, DOCX, DOC, PPTX, XLSX, TXT, MD

Document Extraction → Normalization → Normalized Content

Libraries:

- PyMuPDF
- python-docx
- python-pptx
- openpyxl

## Image Pipeline

OCR Extraction → Vision Analysis → Normalization → Normalized Content

Generate:

- Image Description
- Diagram Description
- Drawing Description
- Object Information

## Audio Pipeline

Whisper → Transcript → Normalization → Normalized Content

## Video Pipeline

Audio Extraction → Whisper → Transcript → Normalization → Normalized Content

Future:

- Frame Extraction

---

# Knowledge Preparation Pipeline

## Metadata Extraction

- File Name
- File Type
- Author
- Language
- Created Date
- Modified Date

## Structure Extraction

- Sections
- Headings
- Tables
- Figures
- Images
- Page Numbers

## Recursive Chunking

- Chunk Size: 800 Tokens
- Chunk Overlap: 100 Tokens

## Metadata Enrichment

### Document Metadata

- Project ID
- Document ID
- File Type

### Section Metadata

- Section Name
- Heading
- Page Number

### Chunk Metadata

- Chunk ID
- Parent Section
- Source Information

## Parent-Child Mapping

Project
→ Document
→ Section
→ Chunk

Purpose:

- Parent Retrieval
- Citation Generation
- Context Assembly

---

# Parallel Index Creation

## Branch A – Vector Index

Chunk
→ Embedding Generation
→ bge-small-en-v1.5
→ Qdrant

## Branch B – BM25 Index

Chunk
→ Tokenization
→ BM25 Index
→ Typesense

---

# Storage Architecture

## MinIO

- Original Files

## MongoDB

- Projects
- Collections
- Files
- Metadata
- Extracted Content
- Parent-Child Relationships

## Qdrant

- Vector Embeddings

## Typesense

- BM25 Keyword Index

---

# Phase 1 Deliverables

- Original Files Stored
- Extracted Content Stored
- Metadata Extracted
- Structure Extracted
- Recursive Chunking Complete
- Parent-Child Relationships Created
- Vector Embeddings Generated
- BM25 Index Created
- Searchable Knowledge Base Created
- Ready for Phase 2 Retrieval & Answering

---

# Deferred To Future Phases

- Knowledge Graph / GraphRAG
- Multi-Agent Architecture
- Agent Memory
- Retrieval Evaluation Framework
- Benchmark Datasets
- Prompt Guardrails
- Observability & Monitoring
- A/B Testing
- Advanced RBAC & Authentication
