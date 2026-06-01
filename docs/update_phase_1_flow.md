# KnowledgeOS — Phase 1: Complete Ingestion, Knowledge Preparation & Indexing Architecture

## Phase 1 Vision

Phase 1 is responsible for transforming raw files into a fully searchable knowledge base.

The platform must:

- Create and manage Projects
- Support multi-format file ingestion
- Detect duplicates using SHA256 hashing
- Process files asynchronously
- Extract information from multiple modalities
- Normalize extracted content into a common structure
- Extract metadata and document structure
- Generate chunks for retrieval
- Enrich chunks with metadata
- Create parent-child relationships
- Generate vector embeddings
- Create BM25 keyword indexes
- Build a searchable knowledge repository
- Prepare the system for Retrieval & Answering in Phase 2

---

# Technology Stack


| Layer                 | Technology           |
| --------------------- | -------------------- |
| Backend API           | FastAPI              |
| Metadata Database     | MongoDB              |
| Object Storage        | MinIO                |
| Message Broker        | Redis                |
| Background Processing | Celery               |
| Vector Database       | Qdrant               |
| Keyword Search Engine | Typesense            |
| Embedding Model       | BGE-M3 (recommended) |
| Chunking Strategy     | Recursive Chunking   |
| Containerization      | Docker Compose       |


---

# User Experience Flow

## Step 1 — Create Project

Users organize knowledge inside Projects.

Examples:

- Azure Learning
- Research Papers
- Customer Support Knowledge Base
- Resume Screening
- Internal Documentation

Each project automatically creates an internal collection.

Relationship:

Project → Collection → Files

Collections remain a backend-only concept.

---

## Step 2 — Upload Files

Supported modalities:

### Documents

- PDF
- DOCX
- DOC
- PPTX
- XLSX
- TXT
- Markdown

### Images

- PNG
- JPG
- JPEG
- WEBP
- TIFF

### Audio

- MP3
- WAV
- AAC
- M4A

### Video

- MP4
- MOV
- MKV
- AVI

---

## Step 3 — Generate SHA256 Hash

Immediately during upload:

- Generate file hash
- Enable deduplication
- Prevent repeated processing
- Reduce storage and compute cost

---

## Step 4 — Store Original File

Store original binary file in MinIO.

Purpose:

- Durable storage
- Version retention
- Future re-processing

---

## Step 5 — Store Metadata

Store file metadata in MongoDB.

Example:

- file_id
- project_id
- collection_id
- file_name
- file_type
- file_hash
- storage_path
- status
- created_at

Initial status:

uploaded

---

# Processing Trigger

Files are NOT automatically processed.

User explicitly clicks:

Process Files

---

# Duplicate Detection Flow

## Hash Lookup

System checks whether the same file hash already exists.

### Duplicate Found

Reuse:

- Extracted content
- Metadata
- Chunks
- Embeddings
- BM25 index information

Associate existing processed data with new project.

Status:

completed

### Duplicate Not Found

Send file to Queue Router.

---

# Queue Router

Routes files based on modality.

## Document Queue

Handles:

- PDF
- DOCX
- DOC
- PPTX
- XLSX
- TXT
- Markdown

## Vision Queue

Handles:

- PNG
- JPG
- JPEG
- WEBP
- TIFF

## Audio Queue

Handles:

- MP3
- WAV
- AAC
- M4A

## Video Queue

Handles:

- MP4
- MOV
- MKV
- AVI

---

# Celery Worker Layer

Workers process jobs in parallel.

Example:

10 uploaded PDFs

document_queue
├── Worker 1
├── Worker 2
├── Worker 3
├── Worker 4
└── Remaining files wait in queue

Benefits:

- Parallel execution
- Horizontal scalability
- High throughput

---

# Modality Pipelines

## A. Document Pipeline

Extraction Libraries:

- PyMuPDF
- python-docx
- python-pptx
- openpyxl

Flow:

Document Extraction
→ Normalization
→ Normalized Content

Output:

Structured text representation.

---

## B. Image Pipeline

Flow:

OCR Extraction
→ Vision Model Analysis
→ Normalization

Vision Analysis Generates:

- Image descriptions
- Diagram explanations
- Object detection information
- Contextual understanding

Output:

Normalized multimodal text.

---

## C. Audio Pipeline

Flow:

Speech-to-Text (Whisper)
→ Transcript Creation
→ Normalization

Output:

Normalized transcript.

---

## D. Video Pipeline

Flow:

Audio Extraction
→ Whisper Transcription
→ Normalization

Future Capability:

Frame Extraction
for visual understanding.

Output:

Normalized transcript-based content.

---

# Common Knowledge Preparation Pipeline

All modalities eventually enter a common pipeline.

---

## 1. Metadata Extraction

Examples:

- File Name
- File Type
- Author
- Created Date
- Modified Date
- Language

---

## 2. Structure Extraction

Extract:

- Sections
- Headings
- Tables
- Figures
- Images
- Page Numbers

Purpose:

Preserve document hierarchy.

---

## 3. Chunking

Recommended Strategy:

Recursive Chunking

Recommended Configuration:

- Chunk Size: 800 tokens
- Chunk Overlap: 100 tokens

Goals:

- Semantic coherence
- Better retrieval quality
- Context preservation

---

## 4. Metadata Enrichment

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
- Source Location
- Source Information

---

## 5. Parent-Child Mapping

Hierarchy:

Project
→ Document
→ Section
→ Chunk

Benefits:

- Parent retrieval
- Better citations
- Context assembly
- Future GraphRAG compatibility

---

# Parallel Index Creation

After chunk creation, indexing happens in parallel.

---

## Branch A — Vector Index

Chunk
→ Embedding Generation
→ BGE-M3
→ Qdrant

Stored:

- Vector embeddings
- Metadata filters
- Semantic search information

---

## Branch B — Keyword Index

Chunk
→ Tokenization
→ BM25 Index Creation
→ Typesense

Stored:

- Keywords
- Term frequencies
- Searchable text index

---

# Storage Architecture

## MinIO

Stores:

- Original files

## MongoDB

Stores:

- Projects
- Collections
- Files
- Extracted Content
- Metadata
- Parent-Child Relationships

## Qdrant

Stores:

- Embeddings
- Semantic search vectors

## Typesense

Stores:

- BM25 keyword index

---

# Status Lifecycle

uploaded
→ queued
→ extracting
→ normalizing
→ chunking
→ indexing
→ completed

Failure Path:

failed

---

# Phase 1 Deliverables

At completion, the system should provide:

- Original files stored
- Extracted content stored
- Metadata extracted
- Structure extracted
- Chunks generated
- Metadata enrichment completed
- Parent-child mappings created
- Vector embeddings generated
- BM25 index created
- Searchable knowledge base ready

---

# Output of Phase 1

Knowledge Base Ready

Components:

- MinIO (Original Files)
- MongoDB (Content + Metadata)
- Qdrant (Vectors)
- Typesense (BM25 Index)

Ready for:

Phase 2 — Retrieval & Answering

---

# Future Phases

Not part of Phase 1:

- Hybrid Retrieval Engine
- Reranking Layer
- GraphRAG
- Neo4j
- Multi-Agent Workflows
- Agent Memory
- Evaluation Frameworks
- Observability
- Authentication & RBAC
- Advanced Search Analytics

