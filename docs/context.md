# Project Context

## Project Overview

KnowledgeOS is a project-centric knowledge management platform. Phase 1 implements the ingestion foundation: users create projects, upload documents, trigger processing, and the system extracts and stores normalized content for future retrieval phases.

**Current phase:** Phase 1 — Ingestion & Extraction (no search, RAG, embeddings, or auth).

---

## Current Architecture Summary

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, TypeScript, TailwindCSS, shadcn/ui, React Query, Zustand, Axios |
| Backend | FastAPI, Pydantic v2, Motor (async MongoDB) |
| Database | MongoDB 7 |
| Object Storage | MinIO (S3-compatible) |
| Message Broker | Redis 7 |
| Background Jobs | Celery workers (document, vision stub, media stub) |
| Containerization | Docker Compose |

---

## Current Folder Structure

```
knowledgebase/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # health, projects, files
│   │   ├── core/                # config, constants, logging
│   │   ├── db/                  # connection, indexes, repositories
│   │   ├── processing/          # extractors, normalization pipeline
│   │   ├── schemas/             # Pydantic request/response models
│   │   ├── services/            # project, file, storage services
│   │   ├── workers/             # Celery app, queue router, tasks
│   │   └── main.py
│   ├── tests/
│   ├── requirements/
│   └── Dockerfile
├── frontend/
│   ├── app/                     # Next.js App Router pages
│   ├── components/              # sidebar, upload, files, dashboard, layout
│   ├── services/                # Axios API client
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
- Project dashboard with stats

### File Upload
- Multi-file drag-and-drop upload
- SHA256 hash generation on upload
- Original files stored in MinIO
- File metadata stored in MongoDB with status `uploaded`
- Supported uploads: PDF, DOCX, PPTX, XLSX, TXT, MD, images, audio, video

### Background Processing
- Manual **Process Files** trigger (no auto-processing on upload)
- Queue router: `document_queue`, `vision_queue`, `audio_video_queue`
- Document extraction: PDF (PyMuPDF), DOCX, PPTX, XLSX, TXT/MD
- Lightweight normalization to common `{ text, location }` structure
- Duplicate hash detection with extraction reuse
- Vision/audio/video queues exist as Phase 1 stubs (mark failed with message)

### Frontend UI
- Fixed 260px sidebar with project list and search
- New project modal with validation
- Project dashboard: header, stats cards, upload zone, file table, process button
- Status badges with color coding
- Empty state when no projects exist
- Auto-polling file status during active processing
- Extracted content viewer: three-panel layout with right-side panel, View action on completed files

### Extracted Content Viewer
- View button on completed files in file table
- Right-side integrated panel (~45% width) for reading merged extracted text
- Merged plain-text output hides page/section internal structure
- Loading skeleton and error states

---

## Features In Progress

None.

---

## Pending Features (Future Phases)

- Authentication / RBAC
- Chunking and embeddings
- Hybrid search (BM25 + dense vectors)
- Chat / Q&A
- OCR (vision queue implementation)
- Audio/video transcription
- GraphRAG, agents, reranking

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

---

## Database Collections

### `projects`
- `project_id`, `name`, `description`, `created_at`

### `collections` (internal, not user-facing)
- `collection_id`, `project_id`, `created_at`

### `files`
- `file_id`, `project_id`, `collection_id`, `filename`, `file_type`, `file_size`, `file_hash`, `storage_path`, `status`, `created_at`, `updated_at`, `error_message`

**Status values:** `uploaded`, `queued`, `extracting`, `normalizing`, `completed`, `failed`

### `extracted_content`
- `file_id`, `source_file_hash`, `normalized_content`, `extraction_metadata`, `created_at`, `updated_at`

---

## Search Capabilities

Not implemented in Phase 1.

---

## Agent Capabilities

Not implemented in Phase 1. Queue architecture prepared for future agent/worker scaling.

---

## User Flows

1. **Create Project** → internal collection auto-created → navigate to dashboard
2. **Upload Files** → hash + MinIO storage + MongoDB metadata (`uploaded`)
3. **Process Files** → hash dedup check → route to queue → Celery worker → extract → normalize → store → `completed`
4. **View Content** → click View on completed file → fetch merged text → read in right-side panel

---

## Known Issues

- PRD Phase 1 scope includes Q&A/retrieval; `phase_1_flow.md` explicitly defers retrieval to later phases (implementation follows `phase_1_flow.md`).

---

## Technical Debt

- Vision and audio/video workers are stubs only
- No authentication (open API in Phase 1)
- No WebSocket progress streaming for processing
- Frontend upload progress is batch-level, not per-file granular from server

---

## Environment Variables

Single root `.env` file (see `.env.example`):

- `APP_NAME`, `APP_ENV`, `LOG_LEVEL`
- `BACKEND_HOST`, `BACKEND_PORT`, `CORS_ORIGINS`
- `MONGODB_URL`, `MONGODB_DB_NAME`
- `REDIS_URL`
- `MINIO_ENDPOINT`, `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`, `MINIO_BUCKET`, `MINIO_SECURE`
- `NEXT_PUBLIC_API_URL`

---

## Deployment Status

Docker Compose configuration ready for local development. Services: frontend, backend, mongodb, redis, minio, celery workers (document, vision, media).

**Start:** `docker compose up --build`

---

## Current Development Status

Phase 1 foundation implemented: full-stack ingestion platform with project management, file upload, Celery-based extraction pipeline, and frontend dashboard integrated with backend APIs.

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

## Future Roadmap

- **Phase 2:** Hybrid retrieval, chat, multi-turn conversations
- **Phase 3:** Knowledge graph, advanced intelligence
- **Phase 4:** Multi-user, enterprise auth, RBAC
- **Phase 5:** Autonomous agents
