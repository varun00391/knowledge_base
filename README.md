# KnowledgeOS

KnowledgeOS is a project-centric knowledge management platform. Phase 1 delivers ingestion: project creation, multi-file upload, asynchronous extraction, and normalized content storage.

## Architecture

```
Frontend (Next.js) → Backend (FastAPI) → MongoDB (metadata)
                                      → MinIO (original files)
                                      → Redis + Celery (background processing)
```

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, TypeScript, TailwindCSS, shadcn/ui |
| Backend | FastAPI, Pydantic v2, Motor |
| Database | MongoDB |
| Object Storage | MinIO |
| Queue | Redis + Celery |

## Prerequisites

- Docker & Docker Compose
- Node.js 20+ (local frontend development)
- Python 3.11+ (local backend development)

## Quick Start (Docker)

1. Copy environment file:

```bash
cp .env.example .env
```

2. Start all services:

```bash
docker compose up --build
```

3. Open the application:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001

## Local Development

### Backend

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements/dev.txt
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

Celery worker (separate terminal):

```bash
cd backend
source .venv/bin/activate
celery -A app.workers.celery_app worker --loglevel=info -Q document_queue,vision_queue,audio_video_queue
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

All variables are defined in the root `.env.example`. Copy to `.env` at the project root.

Key variables:

| Variable | Description |
|---|---|
| `MONGODB_URL` | MongoDB connection string |
| `REDIS_URL` | Redis URL for Celery broker |
| `MINIO_ENDPOINT` | MinIO server address |
| `MINIO_ACCESS_KEY` | MinIO access key |
| `MINIO_SECRET_KEY` | MinIO secret key |
| `NEXT_PUBLIC_API_URL` | Backend URL for frontend |

## Phase 1 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/ready` | Readiness check (MongoDB + MinIO) |
| POST | `/api/v1/projects` | Create project |
| GET | `/api/v1/projects` | List projects |
| GET | `/api/v1/projects/{id}` | Get project with stats |
| POST | `/api/v1/projects/{id}/files` | Upload files |
| GET | `/api/v1/projects/{id}/files` | List project files |
| POST | `/api/v1/projects/{id}/files/process` | Trigger file processing |
| GET | `/api/v1/files/{file_id}/content` | Get merged extracted content |

## Testing

```bash
cd backend
source .venv/bin/activate
PYTHONPATH=. pytest
```

```bash
cd frontend
npm run build
```

## Deployment

Phase 1 runs via Docker Compose with services:

- `frontend` — Next.js app
- `backend` — FastAPI API
- `mongodb` — metadata and extracted content
- `minio` — original file storage
- `redis` — Celery broker
- `celery-worker-document` — document extraction workers
- `celery-worker-vision` — vision queue stub (Phase 1)
- `celery-worker-media` — audio/video queue stub (Phase 1)
