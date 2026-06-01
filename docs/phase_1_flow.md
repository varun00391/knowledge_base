# KnowledgeOS — Phase 1 Architecture & Processing Flow

## Phase 1 Objective

Build a scalable ingestion platform capable of:

- Creating Projects
- Uploading multiple files
- Storing files efficiently
- Processing files asynchronously
- Extracting content from documents
- Storing normalized content
- Preparing the system for future chunking, embeddings, and hybrid retrieval

> **Phase 1 is ONLY focused on ingestion and extraction.**
> No vector database, retrieval, RAG, GraphRAG, agents, OCR pipelines, audio processing, or video processing need to be implemented yet.

---

## Tech Stack


| Layer                 | Technology     |
| --------------------- | -------------- |
| Backend               | FastAPI        |
| Database              | MongoDB        |
| Object Storage        | MinIO          |
| Message Broker        | Redis          |
| Background Processing | Celery         |
| Containerization      | Docker Compose |


---

## User Experience Flow

### Project Creation

Users work inside **Projects**. Examples:

- Azure Learning
- Research Papers
- Resume Screening
- Customer Support Knowledge Base

When a user creates a Project, the system automatically creates an internal **Collection** associated with that Project.

> Collections are a backend concept and should **not** be visible to users.

**Relationship:**

```
Project → Collection → Files
```

---

## File Upload Flow

User uploads one or multiple files.

**Supported Phase 1 formats:**

- PDF
- DOCX
- PPTX
- XLSX
- TXT
- Markdown

**Steps:**

1. Generate SHA256 hash immediately during upload
2. Store original file in MinIO
3. Store file metadata in MongoDB
4. Set status = `"uploaded"`

> No extraction starts automatically. Users must explicitly click **"Process Files"** before processing begins.

---

## MongoDB Collections

### `projects`


| Field       | Description               |
| ----------- | ------------------------- |
| project_id  | Unique project identifier |
| name        | Project name              |
| description | Project description       |
| created_at  | Creation timestamp        |


### `collections`

Internal collection mapping (backend only, not exposed to users).


| Field         | Description                  |
| ------------- | ---------------------------- |
| collection_id | Unique collection identifier |
| project_id    | Associated project           |


### `files`


| Field         | Description               |
| ------------- | ------------------------- |
| file_id       | Unique file identifier    |
| project_id    | Associated project        |
| collection_id | Associated collection     |
| filename      | Original file name        |
| file_type     | File extension/type       |
| file_hash     | SHA256 content hash       |
| storage_path  | MinIO object path         |
| status        | Current processing status |
| created_at    | Upload timestamp          |


**Status values:**


| Status        | Meaning                                  |
| ------------- | ---------------------------------------- |
| `uploaded`    | File stored, awaiting processing trigger |
| `queued`      | Sent to processing queue                 |
| `extracting`  | Worker is extracting content             |
| `normalizing` | Converting to normalized format          |
| `completed`   | Fully processed and stored               |
| `failed`      | Processing error occurred                |


### `extracted_content`

Stores normalized extracted content post-processing.


| Field               | Description                                             |
| ------------------- | ------------------------------------------------------- |
| file_id             | Reference to source file                                |
| normalized_content  | Extracted and normalized text                           |
| extraction_metadata | Metadata from extraction (page count, word count, etc.) |


---

## Processing Flow

When the user clicks **"Process Files"**:

1. Lookup file hash
2. Check if the same file was already processed

**If duplicate:**

- Reuse existing extraction data
- Associate with current project
- Mark as `completed`

**If not duplicate:**

- Send file to Queue Router

---

## Queue Router

The Queue Router is responsible **only for routing** — it does not perform extraction.

It examines the file type and routes files to the appropriate queue.

### `document_queue`

Handles: PDF, DOCX, PPTX, XLSX, TXT, Markdown

### `vision_queue`

Handles: JPG, JPEG, PNG, TIFF, WEBP

> **Phase 1:** Only queue architecture should exist. No OCR or Vision LLM implementation required yet.

### `audio_video_queue`

Handles: MP3, WAV, MP4, MOV, MKV

> **Phase 1:** Only queue architecture should exist. No Whisper or transcription implementation required yet.

---

## Celery Workers

Workers consume jobs from queues. Multiple workers should run in parallel.

**Example — 10 PDFs uploaded:**

```
document_queue
├── PDF1  → Worker1
├── PDF2  → Worker2
├── PDF3  → Worker3
├── PDF4  → Worker4
└── PDF5–10 → wait in queue until a worker becomes available
```

Workers should process jobs concurrently.

---

## Future Auto Scaling

The architecture should support future worker auto-scaling.

**Example trigger:**

```
if queue_length(document_queue) > 100:
    increase_worker_count()
```

Implementation can be added later. Design should remain compatible.

---

## Extraction Layer

Workers call file-type-specific extractors:


| File Type | Library     |
| --------- | ----------- |
| PDF       | PyMuPDF     |
| DOCX      | python-docx |
| PPTX      | python-pptx |
| XLSX      | openpyxl    |


Each extractor returns raw extracted content.

---

## Normalization Layer

After extraction, all file formats are converted into a **common internal structure**.

**Goal:** Regardless of source type, downstream systems consume the same format.

**Example normalized structure:**

```json
{
  "file_id": "abc123",
  "content": [
    {
      "text": "Introduction to Azure Kubernetes Service...",
      "location": "page_1"
    },
    {
      "text": "AKS provides managed Kubernetes clusters...",
      "location": "page_2"
    }
  ]
}
```

Normalization should be **lightweight** in Phase 1.

---

## Storage After Extraction

- **Normalized extracted content** → stored in MongoDB
- **Extraction metadata** → stored in MongoDB
- **Original files** → remain in MinIO

MongoDB stores only metadata and extracted content, not the raw files.

**Example extraction metadata:**

```json
{
  "page_count": 50,
  "word_count": 12000,
  "file_type": "pdf",
  "processing_time": 2.3
}
```

---

## Final Processing Flow (Summary)

```
Create Project
    ↓
Auto Create Internal Collection
    ↓
Upload Files
    ↓
Generate SHA256 Hash
    ↓
Store Original File in MinIO
    ↓
Store Metadata in MongoDB
    ↓
Status = "uploaded"

──────────────────────────────
User Clicks "Process Files"
──────────────────────────────

Hash Lookup
    ↓
Duplicate?
  ├── YES → Reuse Existing Extraction → Status = "completed"
  └── NO  → Queue Router
                ↓
            Route to Appropriate Queue
                ↓
            Celery Workers
                ↓
            Extraction
                ↓
            Normalization
                ↓
            Store Extracted Content
                ↓
            Store Extraction Metadata
                ↓
            Status = "completed"
```

---

## Explicitly Out of Scope for Phase 1

Do **NOT** implement any of the following — these belong to later phases:

- Qdrant (vector store)
- Typesense (BM25 index)
- Chunking
- Embeddings
- Retrieval / RRF
- GraphRAG / Neo4j
- LangGraph agents
- OCR pipelines
- Whisper / audio transcription
- Video processing
- Authentication / RBAC

**Phase 1 focus only:**

- Project Management
- File Upload
- Background Processing (Celery + Redis)
- Content Extraction
- Normalized Storage (MongoDB + MinIO)

