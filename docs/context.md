# Project Context

## Project Overview

KnowledgeOS is a project-centric knowledge management platform. Phase 1 delivered the ingestion foundation; Phase 2 adds hybrid retrieval, citation-backed Q&A, and a chat-first workspace UI.

**Current phase:** Phase 2 — Hybrid RAG & Chat (Phase 1 ingestion complete; no auth yet).

---

## Current Architecture Summary

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, TypeScript, TailwindCSS, shadcn/ui, React Query, Zustand, Axios |
| Backend | FastAPI, Pydantic v2, Motor (async MongoDB) |
| Database | MongoDB 7 |
| Object Storage | MinIO (S3-compatible) |
| Vector Search | Qdrant (dense embeddings) |
| Keyword Search | Typesense (BM25) |
| Embeddings | BGE-M3 via sentence-transformers (1024-dim) |
| LLM | Pluggable provider layer (default: Groq; also OpenAI, Azure OpenAI, Ollama, generic OpenAI-compatible) |
| Message Broker | Redis 7 |
| Background Jobs | Celery workers (document, vision stub, media stub, indexing) |
| Containerization | Docker Compose |

---

## Current Folder Structure

```
knowledgebase/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # health, projects, files, file_content, query
│   │   ├── core/                # config, constants, logging
│   │   ├── db/                  # connection, indexes, repositories
│   │   ├── processing/          # extractors, normalization pipeline
│   │   ├── schemas/             # Pydantic request/response models (file, project, rag)
│   │   ├── services/
│   │   │   ├── knowledge/       # chunking, embedding, Qdrant, Typesense, metadata/structure
│   │   │   ├── llm/             # provider abstraction (Groq, OpenAI, Azure, Ollama)
│   │   │   └── rag/             # query analysis, router, retrievers, fusion, rerank, pipeline
│   │   ├── workers/             # Celery app, queue router, tasks
│   │   └── main.py
│   ├── tests/
│   ├── requirements/
│   └── Dockerfile
├── frontend/
│   ├── app/                     # Next.js App Router pages
│   ├── components/
│   │   ├── chat/                # ChatWindow, ChatMessage, ChatInput, SourceList
│   │   ├── right-panel/         # MetricsPanel, CompactFileTable, UploadFilesButton
│   │   ├── sidebar/             # project list, new project dialog
│   │   ├── dashboard/           # ProjectDashboard, ProjectHeader
│   │   ├── upload/              # ProcessFilesButton
│   │   ├── files/               # StatusBadge (legacy FileTable retained)
│   │   ├── viewer/              # ExtractedContentPanel (legacy, not in main layout)
│   │   └── layout/              # AppShell, EmptyState
│   ├── services/                # Axios API client, query service
│   ├── store/                   # Zustand project selection
│   ├── types/
│   └── Dockerfile
├── docs/
├── .env.example
├── docker-compose.yml
└── README.md
```

---

## Implemented Features

### Project Management
- Create project with name and description
- Auto-create internal collection per project (backend-only, not exposed in UI)
- List and search projects in sidebar
- Project dashboard with stats (shown in right-panel metrics)

### File Upload
- Multi-file upload via right-panel button
- SHA256 hash generation on upload
- Original files stored in MinIO
- File metadata stored in MongoDB with status `uploaded`
- Supported uploads: PDF, DOCX, PPTX, XLSX, TXT, MD, images, audio, video

### Background Processing (Phase 1 Extraction)
- Manual **Process Files** trigger (no auto-processing on upload)
- Queue router: `document_queue`, `vision_queue`, `audio_video_queue`
- Document extraction: PDF (PyMuPDF), DOCX, PPTX, XLSX, TXT/MD
- Lightweight normalization to common `{ text, location }` structure
- Duplicate hash detection with extraction reuse
- Vision/audio/video queues exist as Phase 1 stubs (mark failed with message)

### Knowledge Preparation Pipeline (Phase 2)
After extraction + normalization, document processing continues automatically:
1. Metadata extraction → `document_metadata`
2. Structure extraction → `document_structure`
3. Chunking (800 tokens, 100 overlap) → `chunks`
4. Metadata enrichment on chunks
5. Parent-child relationship mapping → `relationships`
6. Parallel indexing to Qdrant (vectors) and Typesense (BM25)

**Extended file statuses:** `metadata_extracting`, `structure_extracting`, `chunking`, `enriching`, `indexing`, then `completed` or `failed`

### Hybrid RAG Pipeline (Phase 2)
- `POST /api/v1/projects/{project_id}/query` — project-scoped Q&A
- Query analysis: classification, intent, decomposition, entity extraction
- Hybrid query router (rule-based + optional LLM routing)
- Parallel retrieval: BM25 (Typesense), vector (Qdrant), parent, structure, vision
- Weighted RRF fusion
- Cross-encoder reranking (ms-marco-MiniLM-L-6-v2)
- Contextual compression (dedup, relevance filter, optional LLM summarization)
- Citation validation and context assembly
- LLM answer generation via pluggable provider
- Answer validation (faithfulness, completeness, citation support, safety flags)
- Optional metadata filters: `file_ids`, `file_types`, `tags`

### Frontend UI (Knowledge Assistant Workspace)
- **Three-panel layout:** sidebar (260px) | chat (flex) | right panel (340px)
- **Center:** ChatGPT-style conversation — project header, message history, pinned chat input, source citations on assistant replies
- **Right panel:** compact metrics, upload button, process button, compact file table
- Chat input stays fixed at bottom; messages scroll above (ChatGPT-style)
- Empty state when no projects exist
- Auto-polling file status during active processing

### Extracted Content Viewer (Phase 1, legacy)
- Backend `GET /api/v1/files/{file_id}/content` still available
- Frontend viewer components exist but are not in the main Phase 2 layout

---

## Features In Progress

None.

---

## Pending Features (Future Phases)

- Authentication / RBAC
- OCR (vision queue implementation)
- Audio/video transcription
- Knowledge graph search
- Multi-agent workflows
- Conversation persistence / multi-turn history storage
- WebSocket progress streaming for processing

---

## API Inventory

| Method | Endpoint | Purpose | Status |
|---|---|---|---|
| GET | `/health` | Service liveness check | Completed |
| GET | `/ready` | Readiness check (MongoDB + MinIO) | Completed |
| POST | `/api/v1/projects` | Create project + internal collection | Completed |
| GET | `/api/v1/projects` | List projects (optional search) | Completed |
| GET | `/api/v1/projects/{project_id}` | Get project with file stats | Completed |
| POST | `/api/v1/projects/{project_id}/files` | Upload one or more files | Completed |
| GET | `/api/v1/projects/{project_id}/files` | List project files | Completed |
| POST | `/api/v1/projects/{project_id}/files/process` | Trigger processing for uploaded files | Completed |
| GET | `/api/v1/files/{file_id}/content` | Get merged extracted content for a completed file | Completed |
| POST | `/api/v1/projects/{project_id}/query` | Hybrid RAG Q&A with citations | Completed |

---

## Database Collections

### `projects`
- `project_id`, `name`, `description`, `created_at`

### `collections` (internal, not user-facing)
- `collection_id`, `project_id`, `created_at`

### `files`
- `file_id`, `project_id`, `collection_id`, `filename`, `file_type`, `file_size`, `file_hash`, `storage_path`, `status`, `created_at`, `updated_at`, `error_message`

**Status values:** `uploaded`, `queued`, `extracting`, `normalizing`, `metadata_extracting`, `structure_extracting`, `chunking`, `enriching`, `indexing`, `completed`, `failed`

### `extracted_content`
- `file_id`, `source_file_hash`, `normalized_content`, `extraction_metadata`, `created_at`, `updated_at`

### `document_metadata`
- `file_id`, `project_id`, document-level metadata (title, author, dates, tags, etc.)

### `document_structure`
- `file_id`, `project_id`, sections, headings, page mappings, `section_count`

### `chunks`
- `chunk_id`, `file_id`, `project_id`, `section_id`, `chunk_index`, `content`, `heading`, `page_number`, enriched `metadata`, `created_at`

### `relationships`
- Parent-child links between documents, sections, and chunks (`parent_id`, `child_id`, `parent_type`, `child_type`, `project_id`)

---

## Search Capabilities

### Implemented (Phase 2)

| Type | Engine | Notes |
|---|---|---|
| BM25 keyword search | Typesense | Indexed at chunk level during knowledge pipeline |
| Dense vector search | Qdrant | BGE-M3 embeddings, 1024 dimensions |
| Parent retrieval | MongoDB relationships | Expands to parent sections/documents |
| Structure retrieval | MongoDB document_structure | Heading/section-aware lookup |
| Vision retrieval | Stub | Returns image chunks when file type is image |

Retrieval is orchestrated by the RAG pipeline with weighted RRF fusion and cross-encoder reranking.

### Not Yet Implemented

- Knowledge graph search
- Agent-driven multi-hop retrieval
- Full multimodal vision/audio/video retrieval

---

## Agent Capabilities

Not implemented as multi-agent workflows. Phase 2 delivers a single RAG pipeline orchestrator. Queue architecture and modular services are prepared for future agent scaling.

---

## User Flows

1. **Create Project** → internal collection auto-created → navigate to chat workspace
2. **Upload Files** → hash + MinIO storage + MongoDB metadata (`uploaded`)
3. **Process Files** → hash dedup check → route to queue → Celery worker → extract → normalize → knowledge pipeline → index → `completed`
4. **Ask Question** → query analysis → hybrid retrieval → rerank → compress → LLM answer with source citations in chat
5. **View Content** (legacy API) → `GET /files/{file_id}/content` returns merged extracted text

---

## Known Issues

- PRD Phase 1 scope includes Q&A/retrieval; `phase_1_flow.md` explicitly defers retrieval to later phases (Phase 2 now delivers this).
- LLM requires `GROQ_API_KEY` (or equivalent provider key) in root `.env`; missing keys cause query failures at answer generation.
- `/ready` checks MongoDB + MinIO only; does not verify Qdrant or Typesense connectivity.

---

## Technical Debt

- Vision and audio/video workers are stubs only
- No authentication (open API)
- No WebSocket progress streaming for processing
- Chat history is in-memory only (lost on page refresh)
- README still describes Phase 1 only
- Extracted content viewer UI not integrated into Phase 2 layout

---

## Environment Variables

Single root `.env` file (see `.env.example`):

**Application**
- `APP_NAME`, `APP_ENV`, `LOG_LEVEL`
- `BACKEND_HOST`, `BACKEND_PORT`, `CORS_ORIGINS`

**Storage & Database**
- `MONGODB_URL`, `MONGODB_DB_NAME`
- `REDIS_URL`
- `MINIO_ENDPOINT`, `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`, `MINIO_BUCKET`, `MINIO_SECURE`

**Search (Phase 2)**
- `QDRANT_HOST`, `QDRANT_PORT`, `QDRANT_COLLECTION`, `QDRANT_VECTOR_SIZE`
- `TYPESENSE_HOST`, `TYPESENSE_PORT`, `TYPESENSE_API_KEY`, `TYPESENSE_COLLECTION`

**Embeddings & Chunking**
- `EMBEDDING_MODEL`, `EMBEDDING_DEVICE`, `EMBEDDING_BATCH_SIZE`
- `CHUNK_SIZE_TOKENS`, `CHUNK_OVERLAP_TOKENS`

**LLM (Phase 2)**
- `LLM_PROVIDER` (groq | openai | azure_openai | ollama | custom via `LLM_API_KEY`/`LLM_BASE_URL`/`LLM_MODEL`)
- `GROQ_API_KEY`, `GROQ_MODEL`
- `OPENAI_API_KEY`, `OPENAI_MODEL`
- `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_BASE_URL`, `AZURE_OPENAI_MODEL`
- `OLLAMA_BASE_URL`, `OLLAMA_MODEL`

**RAG Tuning**
- `RAG_RETRIEVAL_LIMIT`, `RAG_TOP_K`, `RAG_RERANK_TOP_K`, `RAG_RRF_K`, `RAG_MAX_CONTEXT_TOKENS`
- `RAG_ENABLE_LLM_ROUTER`, `RAG_ENABLE_ANSWER_VALIDATION`, `RAG_ENABLE_LLM_COMPRESSION`, `RAG_CROSS_ENCODER_ENABLED`
- `RERANKER_MODEL`

**Frontend**
- `NEXT_PUBLIC_API_URL`

---

## Deployment Status

Docker Compose configuration ready for local development.

**Services:** frontend, backend, mongodb, redis, minio, qdrant, typesense, celery workers (document, vision, media, indexing).

**Start:** `docker compose up --build`

**Note:** Copy `.env.example` to `.env` and set `GROQ_API_KEY` (or chosen LLM provider key) before using chat.

---

## Current Development Status

Phase 2 hybrid RAG and chat workspace implemented. Full pipeline: upload → extract → chunk → index (Qdrant + Typesense) → query with citation-backed answers. Frontend restructured to chat-first three-panel layout per `docs/frontend_ui_updated.md`.

---

## Decisions Log

### 2026-05-31

Decision:
Aligned `.cursor/backend.mdc` with root `.env` and MongoDB-only architecture.

Reason:
`.cursor/backend.mdc` previously referenced `backend/.env`, Alembic, and SQLAlchemy.

Impact:
Backend uses Motor + repository pattern and root-level environment configuration.

---

### 2026-05-31 (Phase 1 Implementation)

Decision:
Implemented Phase 1 per `docs/phase_1_flow.md` (ingestion only), not PRD Phase 1 Q&A scope.

Reason:
`phase_1_flow.md` is the authoritative Phase 1 implementation spec; explicitly excludes retrieval, embeddings, and auth.

Impact:
Delivered upload + extraction pipeline; search and chat deferred to Phase 2+.

---

### 2026-05-31 (MinIO Phase 1 Storage)

Decision:
Adopt MinIO as the official Phase 1 object storage backend for original uploaded files.

Reason:
User confirmed MinIO for Phase 1. Aligns with `phase_1_flow.md`, S3-compatible API, and future Azure Blob migration path.

Impact:
`architecture.md` updated. Backend stores originals in MinIO bucket `knowledgeos-files` using path `projects/{project_id}/{file_id}/{filename}`. `/ready` endpoint verifies MinIO connectivity.

---

### 2026-06-01 (Phase 2 Hybrid RAG)

Decision:
Implement Phase 2 per `docs/phase_2_flow_2.md` with Qdrant + Typesense hybrid retrieval and pluggable LLM layer (Groq default).

Reason:
User requested Phase 2 after Phase 1 completion; Groq for now with future provider swap via `LLM_PROVIDER`.

Impact:
Added knowledge preparation pipeline (metadata → structure → chunking → indexing), full RAG pipeline, `POST /api/v1/projects/{project_id}/query`, Qdrant and Typesense in Docker Compose, new Celery indexing worker, LLM provider factory supporting Groq/OpenAI/Azure/Ollama/generic.

---

### 2026-06-01 (Chat-First Frontend)

Decision:
Restructure frontend from dashboard-centric to Knowledge Assistant Workspace per `docs/frontend_ui_updated.md`.

Reason:
User requested UI update; chat becomes primary workspace, file management moves to compact right panel.

Impact:
Three-panel layout: sidebar | chat | right panel. New chat components wired to query API. Upload/process/files in 340px right panel.

---

## Future Roadmap

- **Phase 3:** Knowledge graph, advanced intelligence
- **Phase 4:** Multi-user, enterprise auth, RBAC
- **Phase 5:** Autonomous agents
