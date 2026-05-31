# KnowledgeOS · Product Requirements Document
**Version 1.0 · May 2026 · Confidential · Internal Use Only**
**5 Phases · 18+ Month Roadmap**

*A multi-format document intelligence system built on Hybrid Retrieval combining BM25, Dense Vectors, Knowledge Graphs, and Reranking*

---

## 1. Executive Summary

KnowledgeOS is a multi-format document intelligence platform that transforms any collection of files — PDFs, Word docs, spreadsheets, images, videos, audio, code, and more — into an interactive, queryable knowledge base. Unlike conventional RAG systems that rely solely on vector similarity search, KnowledgeOS employs a Hybrid Retrieval Architecture that fuses BM25 keyword search, dense embeddings, knowledge graph traversal, and learned reranking to deliver significantly more accurate and contextually grounded answers.

The platform is designed for individual professionals, research teams, and enterprises who need to retain, retrieve, and reason over large volumes of heterogeneous documents without losing the precision that pure semantic search often sacrifices.

> **VISION** — Core Insight: Most enterprise RAG failures stem from over-reliance on vector similarity. KnowledgeOS treats retrieval as a multi-signal problem — combining sparse, dense, structural, and temporal signals — delivering recall and precision that neither approach achieves alone.

### 1.1 Key Differentiators

- **Hybrid Retrieval Engine** — BM25 + Dense Embeddings + BM42 + Knowledge Graph traversal fused via Reciprocal Rank Fusion (RRF)
- **Universal Ingestion** — PDFs, DOCX, XLSX, PPTX, images (OCR), audio (transcription), video (frame extraction + transcript), code files, web URLs, emails
- **Conversational Memory** — multi-turn Q&A with session context, follow-up handling, and citation grounding
- **No Vendor Lock-In** — bring-your-own-LLM (OpenAI, Anthropic, local Ollama, Azure OpenAI) and bring-your-own-embedding model
- **Explainable Answers** — every response cites exact source documents, page numbers, and confidence scores
- **Phased Architecture** — starts simple, scales to enterprise with each phase

### 1.2 Target Users

| User Segment | Primary Use Case | Key Need |
|---|---|---|
| Individual Professional | Personal knowledge base from research papers, notes, contracts | Fast, accurate Q&A |
| Research Team | Shared document corpus with collaborative annotations | Multi-user, citation accuracy |
| Product Team | PRDs, specs, meeting notes as queryable knowledge | Temporal tracking, change detection |
| Enterprise / Legal | Compliance docs, contracts, policy manuals | Access control, audit trails, PII handling |
| Developer / Builder | Codebase documentation, API references, runbooks | Code-aware retrieval, syntax search |

---

## 2. Problem Statement & Market Context

Today's knowledge workers drown in unstructured data spread across cloud storage, email attachments, shared drives, wikis, and local machines. Existing solutions fall into two camps: basic keyword search (fast but imprecise, misses semantic intent) or pure vector RAG (good at semantic but poor at exact term matching, names, codes, IDs). Neither solves the fundamental challenge of heterogeneous retrieval — combining exact match precision with semantic recall.

### 2.1 Core Problems Solved

- **Information silos** — documents trapped in different formats and locations with no unified query interface
- **Retrieval inaccuracy** — pure embedding search misses keyword-critical queries (product codes, proper nouns, legal clauses)
- **No multi-format intelligence** — most tools handle PDFs well but fail on images, videos, spreadsheets, audio
- **Answer hallucination** — LLMs generate plausible but ungrounded answers without citing sources
- **No conversational continuity** — each query is stateless; follow-up questions lose prior context
- **Cost unpredictability** — embedding every token into a proprietary vector DB is expensive at scale

> **MARKET** — Market Opportunity: The enterprise search and knowledge management market is projected to exceed $15B by 2028. RAG-augmented systems are the dominant paradigm shift, but most implementations are brittle single-retrieval-method systems. KnowledgeOS addresses this gap with a production-grade hybrid approach.

---

## 3. System Architecture Overview

### 3.1 Hybrid Retrieval Engine (HRE)

The Hybrid Retrieval Engine is the core differentiator of KnowledgeOS. Rather than choosing between keyword and semantic search, HRE runs multiple retrieval strategies in parallel and fuses their results.

#### Retrieval Signal Stack

| Signal | Method | Best For | Weakness |
|---|---|---|---|
| Sparse (Lexical) | BM25 / BM42 | Exact terms, codes, IDs, legal clauses | Misses synonyms, paraphrases |
| Dense (Semantic) | text-embedding-3-large, BGE-M3 | Conceptual queries, paraphrases | Misses rare/exact terms |
| Structural | Knowledge Graph (Neo4j/Kuzu) | Multi-hop reasoning, entity chains | Requires entity extraction overhead |
| Metadata / Temporal | Filter + date-weighted boost | Recent docs, specific authors, file types | Domain-specific tuning needed |
| Re-ranking | cross-encoder (BGE-Reranker-v2) | Final precision pass over top-K results | Adds ~100–200ms latency |

#### Fusion Strategy

- **Reciprocal Rank Fusion (RRF)** as default: `score = Σ 1/(k + rank_i)` across all retrieval signals
- Configurable weights per signal — users can tune BM25 vs dense vs graph contribution per collection
- Adaptive fusion — query classifier detects query type (factual/conceptual/comparative) and shifts weights accordingly
- Late interaction models (ColBERT-style) as optional premium retrieval tier for high-precision use cases

### 3.2 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | Next.js 14 + React + Tailwind CSS | Web UI, drag-drop upload, chat interface |
| API Gateway | FastAPI + Pydantic v2 | REST + WebSocket endpoints, validation |
| Orchestration | LangGraph | Agentic retrieval pipelines, multi-step reasoning |
| Vector Store | Qdrant | Dense embeddings, collection management, hybrid search |
| BM25 Index | Elasticsearch / Typesense | Inverted index, full-text search, faceting |
| Knowledge Graph | Neo4j / Kuzu (embedded) | Entity relationships, multi-hop traversal |
| Document Store | MongoDB | Raw chunks, metadata, ingestion state |
| File Storage | MinIO (local) / Azure Blob | Original file persistence |
| Task Queue | Celery + Redis | Async ingestion, background processing |
| LLM Layer | LiteLLM proxy | Unified interface: OpenAI, Anthropic, Ollama |
| Observability | Langfuse + OpenTelemetry | LLM traces, retrieval quality, latency |
| Auth | Supabase Auth / Auth0 | JWT, RBAC, API keys |

---

## 4. Universal Ingestion Pipeline

The ingestion pipeline is the first critical component. It must handle virtually any file format, extract structured content, generate multiple index representations, and do so reliably at scale.

### 4.1 Supported File Formats

| Category | Formats | Extraction Method |
|---|---|---|
| Documents | PDF, DOCX, DOC, ODT, RTF, TXT, MD | PDFPlumber, python-docx, Pandoc, Unstructured |
| Spreadsheets | XLSX, XLS, CSV, ODS | openpyxl, pandas — preserve table structure |
| Presentations | PPTX, PPT, ODP | python-pptx, slide-by-slide text + speaker notes |
| Images | PNG, JPG, JPEG, TIFF, BMP, WebP, HEIC | OCR via Tesseract / PaddleOCR + CLIP embeddings |
| Audio | MP3, WAV, M4A, FLAC, OGG | Whisper transcription — word-level timestamps |
| Video | MP4, MOV, AVI, MKV, WebM | PyAV frame extraction + Whisper audio transcript |
| Code | Python, JS, TS, Java, Go, Rust, SQL, etc. | Tree-sitter AST parsing, function-level chunking |
| Web / URLs | Any public webpage | Trafilatura / Playwright for JS-heavy pages |
| Email | EML, MSG, MBOX | mailparser — headers, body, attachments recursively |
| Archives | ZIP, TAR, GZ | Recursive extraction, process each file individually |
| Notebooks | IPYNB | nbformat — code cells + markdown + output text |

### 4.2 Chunking Strategies

- **Semantic chunking** — split on semantic boundaries (paragraphs, sections) not fixed token counts
- **Hierarchical chunking** — store parent chunks (sections) and child chunks (paragraphs) for context expansion
- **Sentence-window indexing** — embed sentence, retrieve surrounding window for LLM context
- **Table-aware chunking** — keep table rows/columns together; embed table header with each data row
- **Code-aware chunking** — function-level chunks preserving class context via Tree-sitter
- **Overlap strategy** — configurable overlap (default 10–15%) to prevent context loss at boundaries

> **ARCH** — Architecture Note: All ingestion runs asynchronously via Celery workers. Users get immediate upload confirmation; processing status is streamed via WebSocket. Failed files are queued for retry with exponential backoff. Ingestion metadata (chunk count, token count, status, errors) is persisted in MongoDB.

---

## 5. Phased Product Roadmap

KnowledgeOS is designed as an iteratively growing platform. Each phase delivers a shippable product while building toward the full vision. Phases are sequential — later phases depend on foundations from earlier ones.

### Phase 1 — Foundation: Core Upload & Q&A Engine
*Weeks 1–10 · MVP: A working document upload + query system*

- File Upload UI — drag-and-drop zone, multi-file support, progress indicators, file type validation
- Supported formats: PDF, DOCX, TXT, MD, PPTX, XLSX (Phase 1 priority set)
- Basic ingestion pipeline: text extraction → fixed-size chunking → embedding → Qdrant upsert
- BM25 index setup alongside vector index (Elasticsearch or Typesense)
- Hybrid search: RRF fusion of BM25 + dense retrieval (no reranking yet)
- Single-turn Q&A: query → retrieve top-K chunks → LLM answer generation with source citations
- Simple chat UI: question box, answer display, source document links
- Collection management: create named collections, upload to specific collections, list/delete
- Metadata display: file name, upload date, chunk count, ingestion status
- Local LLM support via Ollama (Llama 3, Mistral) + OpenAI API option
- FastAPI backend with Pydantic schemas, Qdrant client, basic error handling
- Next.js frontend with file manager sidebar and chat panel
- Docker Compose for local development (all services containerized)

### Phase 2 — Enhanced Retrieval & Multi-turn Conversations
*Weeks 11–20 · Shift from basic RAG to truly hybrid, conversational system*

- Cross-encoder reranker integration (BGE-Reranker-v2-M3) for post-retrieval precision boost
- Query rewriting: LLM-generated sub-queries for complex questions, HyDE (Hypothetical Document Embedding)
- Multi-turn conversation: session context, follow-up handling, conversation history in Redis
- Contextual compression: extract only relevant sentence windows from retrieved chunks
- Image ingestion: OCR (PaddleOCR), CLIP visual embeddings stored in separate Qdrant collection
- Audio ingestion: Whisper transcription with word timestamps, speaker diarization (pyannote)
- Ingestion queue dashboard: progress bars, retry controls, per-file status tracking
- Source viewer: inline PDF/image preview at cited page, highlighting referenced text
- Answer streaming via Server-Sent Events (real-time token streaming to UI)
- Basic evaluation: RAGAS scores (faithfulness, relevance, context recall) per query
- Langfuse integration: trace every retrieval + LLM call with latency and token cost
- Retrieval explainability panel: show which sources were retrieved, their scores, retrieval method

### Phase 3 — Knowledge Graph + Advanced Intelligence
*Weeks 21–34 · Move beyond chunk retrieval to entity-level reasoning*

- Entity extraction pipeline: Named Entity Recognition (NER) on all ingested chunks via spaCy / GLiNER
- Knowledge Graph construction: entities as nodes, relations as edges in Neo4j/Kuzu
- Graph RAG: multi-hop traversal for questions spanning multiple documents or entities
- Adaptive fusion weights: query classifier routes to BM25 / dense / graph based on query type
- Video ingestion: PyAV frame extraction every N seconds + Whisper transcript + CLIP frame embeddings
- Table intelligence: semantic search over individual cells, formula-aware extraction from Excel
- Code intelligence: Tree-sitter AST for Python/JS/SQL, function-level retrieval, docstring linking
- Document relationship mapping: detect citations, references, and topic overlap across files
- Semantic deduplication: near-duplicate chunk detection using MinHash LSH
- User annotations: highlight passages, add personal notes, star important chunks
- Collection sharing: share read-only or collaborative collection links
- Question clustering: auto-group similar past questions, surface popular/frequent Q&A pairs
- Temporal query support: "what changed since last month", "most recent policy on X"

### Phase 4 — Multi-user Platform & Enterprise Readiness
*Weeks 35–50 · From personal tool to collaborative team platform*

- Authentication: Supabase Auth / Auth0 with Google OAuth, magic links, SSO (SAML 2.0)
- RBAC: roles — Owner, Admin, Editor, Viewer — per collection and per workspace
- Multi-workspace: isolated namespaces per team/organization with separate billing quotas
- Audit logging: who queried what, when; full ingestion + deletion audit trail
- PII detection: scan incoming documents for PII (emails, phone, Aadhaar, PAN); mask or block
- Access control on retrieval: users only retrieve from collections they have access to
- API key management: issue per-project API keys for embedding KnowledgeOS into other tools
- Webhooks: event-driven notifications for ingestion completion, new uploads, answer failures
- Slack / Teams bot: query your knowledge base from within Slack or Microsoft Teams
- Bulk ingestion: folder sync from Google Drive, Dropbox, SharePoint, OneDrive via OAuth connectors
- Scheduled re-ingestion: auto-sync connected sources on a cron schedule, detect changed files
- LLM cost dashboard: per-user, per-collection token consumption and cost breakdown
- Usage analytics: most queried collections, popular questions, retrieval latency P50/P95/P99
- White-label support: custom domain, logo, color scheme for enterprise deployments

### Phase 5 — Autonomous Agents & Advanced AI Features
*Months 13–18 · Agentic intelligence, autonomous research, multi-modal fusion*

- Research Agent: given a question, autonomously generates sub-questions, retrieves, synthesizes a full report
- AutoResearch loop: iterative refinement — evaluate answer quality, retrieve more if confidence low
- Contradiction detection: find conflicting statements across documents, surface to user with citations
- Document Q&A comparator: "compare policy A vs policy B on topic X" across multiple documents
- Proactive insights: background agent surfaces newly relevant passages when new docs are ingested
- Multi-modal fusion: answer questions that require combining text, table, image, and audio evidence
- Fine-tuned embedding model: domain-specific fine-tuning on your corpus for higher retrieval accuracy
- Synthetic Q&A generation: auto-generate a FAQ from each document for warm-start retrieval
- Feedback-driven learning: thumbs up/down on answers feeds back into retrieval ranking weights
- LangGraph agentic pipeline: tool-use agents (calculator, code interpreter, web search) for richer answers
- Memory layers: short-term (session), mid-term (collection), long-term (user preference) memory
- Answer versioning: track how answers change over time as documents are updated
- Public knowledge base: optionally publish a collection as a public-facing chatbot with branding
- Mobile app: React Native client with offline-capable cached answers and voice query input

---

## 6. Feature Specifications

### 6.1 Collection Management

A Collection is the fundamental organizational unit in KnowledgeOS — analogous to a project folder but backed by its own set of indexes.

- Each collection has independent Qdrant namespace, BM25 index, and optionally a dedicated knowledge graph
- Collection types: Personal (private), Shared (team-readable), Public (world-readable with optional password)
- Collection settings: default LLM, embedding model, chunk size, retrieval weights, language
- Collection statistics: file count, total chunks, token count, storage used, query count
- Collection export: export all Q&A pairs, all source documents, or the knowledge graph as JSON/CSV
- Collection cloning: duplicate a collection's structure for a new project

### 6.2 Query Interface

- Natural language question input with multi-line support
- Query modes: Standard (fast), Deep (rerank + graph), Research (agent-driven, multi-step)
- Source filter: narrow retrieval to specific files, date ranges, or file types before querying
- Answer format control: prose, bullet points, table, step-by-step, code block
- Confidence display: retrieval score, reranker score, and LLM self-assessed certainty
- Follow-up suggestions: auto-generated related questions based on the retrieved context
- Conversation branching: fork a conversation thread to explore alternative query paths

### 6.3 Answer Quality & Citations

- Every answer includes inline citations with source document name, page/timestamp, and chunk excerpt
- Citation click-through: open the source document at the exact cited location
- Answer faithfulness check: automated RAGAS faithfulness score shown to user as quality indicator
- Hallucination guard: if retrieved context is insufficient, answer returns "Not found in your documents" rather than hallucinating
- Multi-document synthesis: explicitly indicate when an answer draws from 2+ documents

### 6.4 Retrieval Tuning (Power Users)

Advanced users and developers can tune retrieval parameters per collection:

| Parameter | Default | Description |
|---|---|---|
| BM25 Weight | 0.4 | Contribution of keyword search in RRF fusion |
| Dense Weight | 0.4 | Contribution of semantic search in RRF fusion |
| Graph Weight | 0.2 | Contribution of knowledge graph retrieval |
| Top-K Retrieval | 20 | Number of chunks fetched before reranking |
| Rerank Top-N | 5 | Chunks passed to LLM after reranking |
| Chunk Size | 512 tokens | Target chunk size during ingestion |
| Chunk Overlap | 64 tokens | Overlap between consecutive chunks |
| Context Window | Sentence ±2 | Window expanded around retrieved chunk |

---

## 7. Non-Functional Requirements

### 7.1 Performance Targets

| Metric | Target | Notes |
|---|---|---|
| Retrieval Latency (P95) | < 400ms | BM25 + dense + RRF without reranking |
| Retrieval + Reranking (P95) | < 700ms | With cross-encoder reranking pass |
| First LLM Token (TTFT) | < 1.5s | Depends on LLM provider; target for OpenAI/Anthropic |
| PDF Ingestion (100 pages) | < 60s | Including chunking, embedding, BM25 index update |
| Audio Ingestion (60 min) | < 180s | Whisper transcription (faster-whisper GPU) |
| Video Ingestion (10 min) | < 120s | Frame sampling at 1fps + audio transcript |
| Concurrent Users (Phase 1) | 10 | Single-node Docker Compose deployment |
| Concurrent Users (Phase 4) | 1000+ | Kubernetes with horizontal pod autoscaling |

### 7.2 Security & Privacy

- All file uploads encrypted at rest (AES-256) and in transit (TLS 1.3)
- API keys and secrets stored in environment variables / HashiCorp Vault (never in code)
- PII scanning on ingestion (Phase 4) using Presidio or similar, with masking options
- Data residency options: choose storage region for enterprise deployments
- GDPR compliance: right to deletion (delete collection purges all vectors, chunks, graph nodes, originals)
- SOC 2 Type II readiness (Phase 4+): audit logging, access controls, change management

### 7.3 Reliability & Operations

- Ingestion is idempotent: re-uploading the same file detects duplicate via content hash, skips re-processing
- Failed ingestion retried 3x with exponential backoff, then moved to dead-letter queue with admin alert
- Graceful degradation: if BM25 index is down, fall back to dense-only retrieval with warning
- Health check endpoints for all services (`/health`, `/ready`)
- Backup strategy: daily Qdrant snapshots, MongoDB Atlas backups, MinIO replication

---

## 8. Evaluation Framework & Observability

### 8.1 Retrieval Quality Metrics

Continuous evaluation is built into the platform from Phase 1, not bolted on later.

- **RAGAS suite**: Faithfulness, Answer Relevancy, Context Recall, Context Precision scored automatically
- **Retrieval hit rate**: % of queries where the correct source document appeared in top-K
- **MRR (Mean Reciprocal Rank)**: ranking quality of correct documents in retrieval results
- **Semantic similarity**: embedding cosine similarity between question and retrieved chunks
- **User feedback loop**: thumbs up/down on answers, optional reason tagging, fed into reranking tuning

### 8.2 Langfuse Tracing

- Every query traced end-to-end: query expansion → BM25 retrieval → dense retrieval → RRF → rerank → LLM generation
- Token counts and estimated cost per query (per LLM provider pricing)
- Latency breakdown per stage: where is time being spent?
- Retrieval score distribution: visualize score distribution across retrieval methods
- Drift detection: alert if average retrieval quality drops below threshold over rolling window

### 8.3 Admin Analytics Dashboard

- Daily/weekly active users, query volume, collection growth
- Most queried collections and most popular questions (anonymized)
- LLM cost leaderboard: which users / collections consume the most tokens
- Ingestion pipeline health: success rate, average processing time, queue depth
- Retrieval method contribution: what % of final answers relied primarily on BM25 vs dense vs graph

---

## 9. API Design (REST + WebSocket)

### 9.1 Core REST Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /collections | Create a new collection with settings |
| GET | /collections | List all collections for authenticated user |
| DELETE | /collections/{id} | Delete collection + all vectors, chunks, files |
| POST | /collections/{id}/ingest | Upload file(s) for ingestion (multipart) |
| GET | /collections/{id}/files | List files in collection with ingestion status |
| DELETE | /collections/{id}/files/{fid} | Remove file and its chunks from indexes |
| POST | /collections/{id}/query | Submit query, get answer + citations (sync) |
| POST | /collections/{id}/query/stream | Submit query, stream answer tokens (SSE) |
| GET | /collections/{id}/conversations | List past conversations for a collection |
| POST | /conversations/{cid}/messages | Add message to existing conversation |
| GET | /admin/usage | Token usage, cost, and query stats (admin only) |
| POST | /ingest/url | Ingest a public webpage URL into a collection |

### 9.2 WebSocket Events

- `ws://host/ws/ingest/{job_id}` — stream ingestion progress: `{stage, progress, chunk_count, error}`
- `ws://host/ws/query/{session_id}` — stream LLM answer tokens + intermediate retrieval events
- `ws://host/ws/notifications` — real-time alerts for ingestion completion, errors, shared collection updates

---

## 10. UI/UX Design Principles

### 10.1 Layout Philosophy

- Three-panel layout: left sidebar (file manager / collections), center (chat), right (source viewer)
- File manager: tree view with folders, file type icons, ingestion status badges, search/filter
- Chat panel: streaming answer display, citation chips inline with text, confidence bar
- Source viewer: PDF/image render with highlighted cited passage, scroll-to-citation
- Responsive: collapse side panels on tablet, full-screen chat on mobile

### 10.2 Key UX Moments

- Drag-and-drop anywhere on screen to upload — no hunting for an upload button
- Instant visual feedback on ingestion: file icon animates while processing, turns green on complete
- First query experience: suggest sample questions based on ingested document titles
- Empty state: clear onboarding — "Upload your first document to start asking questions"
- Citation interaction: hover over citation chip to see excerpt preview without opening full viewer
- Keyboard-first: `Cmd+K` to open query, `Cmd+U` to upload, `Cmd+N` for new collection

### 10.3 Retrieval Transparency

A dedicated "How did I answer this?" panel shows users exactly how their answer was constructed:

- Retrieved chunks list with BM25 score, dense score, and combined RRF score
- Which retrieval method contributed each piece of evidence
- Reranker score vs pre-rerank score (shows the reranker's contribution)
- LLM prompt sent (optional, developer mode): full context window content

---

## 11. Open Questions & Decision Log

| Question | Options | Status |
|---|---|---|
| BM25 engine for Phase 1 | Elasticsearch vs Typesense vs in-memory BM25 (rank-bm25) | Lean toward Typesense — lighter weight for local dev, good enough for Phase 1 |
| Default embedding model | text-embedding-3-large vs BGE-M3 (local) | BGE-M3 for offline/cost-sensitive; OpenAI for quality-first |
| Knowledge Graph engine | Neo4j (managed) vs Kuzu (embedded, no server) | Kuzu for Phase 1-2 (embedded), migrate to Neo4j in Phase 3 when graph queries become complex |
| Video frame sampling rate | 1fps vs keyframe-only vs scene-boundary detection | Scene-boundary detection preferred but complex; 1fps for Phase 3 MVP |
| Reranker model hosting | Remote API (Cohere Rerank) vs local (BGE-Reranker) | Local BGE-Reranker for privacy + zero marginal cost |
| Auth provider | Supabase Auth vs Auth0 vs self-hosted Keycloak | Supabase for Phase 1-3 (simple), Auth0 / Keycloak for enterprise SSO in Phase 4 |
| Pricing model | Freemium / Usage-based / Flat subscription | TBD post-MVP user research |

---

## 12. Success Metrics by Phase

| Phase | Technical Metrics | Product Metrics |
|---|---|---|
| 1 | Ingestion success rate > 95%, P95 query latency < 500ms | User can upload 10 docs and get grounded answers in < 10 min from setup |
| 2 | RAGAS faithfulness > 0.85, context recall > 0.80 | Users complete 5+ multi-turn conversations without answer degradation |
| 3 | Graph-augmented queries outperform dense-only by > 15% on multi-hop benchmarks | User annotations and starred chunks grow — sign of trust and engagement |
| 4 | Zero privilege-escalation incidents, audit log 100% coverage | Teams of 5+ active users per workspace, DAU/MAU > 0.4 |
| 5 | Research agent produces verifiable multi-source reports with > 90% factual accuracy | Public knowledge bases with external traffic, API integrations live |

---

## 13. Appendix

### A. Recommended Starting Stack (Phase 1 Local Dev)

| Service | Image / Package | Role |
|---|---|---|
| Qdrant | qdrant/qdrant:latest | Vector store for dense embeddings |
| Typesense | typesense/typesense:27.0 | BM25 / full-text search |
| MongoDB | mongo:7 | Chunk metadata, ingestion state, conversations |
| MinIO | minio/minio:latest | S3-compatible file storage for originals |
| Redis | redis:7-alpine | Celery broker + conversation session cache |
| Celery Worker | Custom FastAPI worker image | Async ingestion processing |
| Ollama | ollama/ollama:latest | Local LLM inference (Llama 3.2, Mistral) |
| Langfuse | langfuse/langfuse:latest | LLM observability and tracing |
| Next.js | Node 20 + npm | Frontend dev server |
| FastAPI | Python 3.11 + uvicorn | Backend API server |

### B. Hybrid Retrieval Data Flow (Phase 1)

1. User submits query Q
2. Optional: LLM rewrites Q into Q' for clarity / HyDE generates hypothetical passage
3. Parallel retrieval: BM25 search over Typesense returns top-K₁ with TF-IDF scores
4. Dense retrieval: embed Q' with BGE-M3, cosine search in Qdrant returns top-K₂
5. RRF fusion: combine K₁ + K₂, deduplicate, compute RRF score for each chunk
6. *(Phase 2+)* Cross-encoder reranker re-scores top-20 fused chunks, returns top-5
7. Contextual compression: extract relevant sentences from each top-5 chunk
8. LLM generation: stream answer with inline citations referencing source chunk metadata
9. Log trace to Langfuse, store Q&A to MongoDB conversation history

### C. Entity & Relation Types for Knowledge Graph (Phase 3)

| Entity Type | Example | Extracted By |
|---|---|---|
| PERSON | Sundar Pichai, Dr. Sharma | spaCy NER / GLiNER |
| ORGANIZATION | Google, SEBI, Apollo Hospitals | spaCy NER |
| DATE / TIME | Q3 2024, 15 March 2025 | spaCy + dateparser |
| PRODUCT / SERVICE | GPT-4o, Nifty 50 index | Custom NER / regex |
| LOCATION | Mumbai, Bengaluru, Delhi NCR | spaCy NER + geocoder |
| CONCEPT | inflation, neural network, CAGR | KeyBERT topic extraction |
| RELATION: mentions | Doc A mentions Person X | Co-occurrence in same chunk |
| RELATION: authored_by | Document authored_by Person | Metadata extraction |
| RELATION: related_to | Topic X related_to Topic Y | Semantic similarity > 0.85 |

---

*KnowledgeOS PRD v1.0 · Confidential · This document is a living artifact — update as the product evolves*
