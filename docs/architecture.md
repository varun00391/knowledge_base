# KnowledgeOS Architecture

Last Updated: 2026-05-31

---

# 1. System Vision

## Purpose

KnowledgeOS is a centralized knowledge management platform that enables users to create projects, upload knowledge assets, search information, and interact with their knowledge through AI-powered retrieval and chat.

The platform is designed to become a long-term knowledge operating system rather than a simple document chatbot.

---

# 2. Core Design Principles

## Project-Centric Design

Every project acts as an isolated knowledge workspace.

---

## Hybrid Retrieval First

The system must never rely on embeddings alone.

Knowledge retrieval should combine multiple retrieval signals.

---

## Multi-Format Knowledge

The platform should support:

- Documents
- Images
- Audio
- Video
- Structured Data
- Future Knowledge Graphs

---

## Modular Architecture

Components should remain loosely coupled and independently scalable.

---

## Vendor Agnostic Design

The architecture should not depend on a specific vector database, cloud provider, or LLM vendor.

---

# 3. High-Level Architecture

User
↓
Frontend Application
↓
Backend API Layer
↓
Knowledge Processing Layer
↓
Knowledge Storage Layer
↓
Search & Retrieval Layer
↓
Knowledge Intelligence Layer
↓
Agent Layer
↓
LLM Layer
↓
Response Generation

---

# 4. Frontend Architecture

## Technology Stack

- Next.js
- TypeScript
- TailwindCSS
- shadcn/ui
- React Query
- Zustand

---

## Major Modules

### Dashboard

Responsibilities:

- Project Management
- Project Creation
- Project Listing

---

### Project Workspace

Responsibilities:

- File Upload
- File Management
- Knowledge Navigation

---

### Search Interface

Responsibilities:

- Search
- Filtering
- Result Exploration

---

### Chat Interface

Responsibilities:

- Question Answering
- Citation Display
- Conversation History

---

### Settings

Responsibilities:

- User Settings
- Project Settings

---

# 5. Backend Architecture

## Technology Stack

- FastAPI
- Python
- Pydantic
- MongoDB
- MinIO (Phase 1 object storage)
- Redis
- Celery
- Docker

---

## Layered Design

### API Layer

Responsibilities:

- Routing
- Validation
- Authentication
- Response Handling

---

### Service Layer

Responsibilities:

- Business Logic
- Workflow Orchestration

---

### Repository Layer

Responsibilities:

- Database Operations
- Data Access Abstraction

---

### Infrastructure Layer

Responsibilities:

- Object Storage Services (MinIO)
- Cache Services (Redis)
- Background Job Services (Celery)
- Search Services
- External Integrations

---

# 6. Project Architecture

Project
↓
Files
↓
Knowledge Processing
↓
Knowledge Storage
↓
Search
↓
Chat

Default Behavior:

- Project Isolation Enabled
- Cross Project Search Disabled

Future:

- Organization Knowledge Base
- Multi-Project Search

---

# 7. Supported Knowledge Sources

## Documents

- PDF
- DOCX
- TXT
- Markdown

---

## Spreadsheets

- XLSX
- CSV

---

## Presentations

- PPTX

---

## Images

- PNG
- JPG
- JPEG
- WEBP

---

## Audio

- MP3
- WAV
- M4A

---

## Video

- MP4
- MOV

---

# 8. Knowledge Processing Architecture

Upload  
↓  
File Validation  
↓  
Metadata Extraction  
↓  
Content Extraction  
↓  
Content Normalization  
↓  
Chunk Generation  
↓  
Index Generation  
↓  
Knowledge Storage

---

## Future Processing Enhancements

- OCR
- Table Extraction
- Form Extraction
- Entity Extraction
- Relationship Extraction
- Knowledge Graph Construction

---

# 9. Storage Architecture

## Raw File Storage

Purpose:

Store original uploaded files.

Phase 1:

- MinIO (S3-compatible object storage)
- Bucket-per-environment with project-scoped object paths
- Original files never stored in MongoDB

Object path convention:

```
projects/{project_id}/{file_id}/{filename}
```

Future:

- Azure Blob Storage (production target; MinIO API compatibility eases migration)

---

## Metadata Storage

Database:

MongoDB

Purpose:

Store:

- Users
- Projects
- Files
- Processing Status
- Conversations
- Agent Metadata
- Search Metadata

---

## Cache Layer

Technology:

Redis

Purpose:

- Query Caching
- Search Caching
- Session Storage
- Rate Limiting
- Temporary Processing Data
- Agent Communication
- Workflow Coordination
- Future Queue Management

---

## Search Storage

Purpose:

Store searchable knowledge.

Current:

- MongoDB Indexes

Future:

- BM25 Indexes
- Vector Indexes
- Knowledge Graph Indexes

---

# 10. Search Design Principles

KnowledgeOS must never depend on a single retrieval mechanism.

Retrieval quality should be determined using multiple signals:

- Keyword Relevance
- Semantic Similarity
- Metadata Relevance
- File Relationships
- User Context
- Project Context

The architecture should support future integration of:

- Knowledge Graph Search
- Agent-Based Retrieval
- Multi-Hop Retrieval
- Personalized Search
- Federated Search

---

# 11. Search Architecture

User Query
↓
Query Understanding Layer
↓
Retrieval Layer
↓
Candidate Fusion Layer
↓
Knowledge Intelligence Layer
↓
Reranking Layer
↓
Context Builder
↓
LLM Layer
↓
Final Response

---

## Query Understanding Layer

Responsibilities:

- Query Parsing
- Intent Detection
- Query Classification
- Query Rewriting
- Query Expansion
- Metadata Extraction
- Entity Extraction

---

## Retrieval Layer

### Keyword Search

Purpose:

Exact Match Retrieval

Technology:

BM25

---

### Semantic Search

Purpose:

Meaning-Based Retrieval

Technology:

Embeddings

---

### Metadata Search

Purpose:

Metadata Filtering

Examples:

- Dates
- Users
- Projects

---

### Filename Search

Purpose:

File Discovery

---

### Tag Search

Purpose:

Category-Based Retrieval

---

### Structured Data Search

Purpose:

Spreadsheet and Structured Data Search

---

### Future Search Types

- Graph Search
- Relationship Search
- Knowledge Graph Search

---

## Candidate Fusion Layer

Purpose:

Combine retrieval results from multiple retrieval methods.

Possible Strategies:

- Reciprocal Rank Fusion
- Weighted Fusion
- Hybrid Ranking

---

## Knowledge Intelligence Layer

Purpose:

Improve retrieval quality through advanced reasoning.

Capabilities:

- Parent Child Retrieval
- Hierarchical Retrieval
- Multi-Hop Retrieval
- Related Document Discovery
- Knowledge Graph Traversal
- Agent-Assisted Retrieval

---

## Reranking Layer

Purpose:

Improve result relevance.

Approaches:

- Cross Encoder Reranking
- LLM Reranking
- Custom Ranking Models

---

## Context Builder

Responsibilities:

- Chunk Selection
- Deduplication
- Context Compression
- Citation Mapping
- Token Optimization

---

# 12. Knowledge Retrieval Flow

User Query
↓
Query Understanding
↓
Hybrid Retrieval
↓
Candidate Fusion
↓
Knowledge Intelligence
↓
Reranking
↓
Context Building
↓
LLM
↓
Answer + Citations

---

# 13. Agent Architecture

## Current State

Single Backend Workflow

---

## Future State

Multi-Agent Architecture

---

### Coordinator Agent

Responsibilities:

- Workflow Orchestration
- Agent Coordination

---

### Retrieval Agent

Responsibilities:

- Search Execution
- Context Retrieval

---

### File Processing Agent

Responsibilities:

- File Understanding
- Metadata Generation

---

### Summarization Agent

Responsibilities:

- Summary Generation

---

### Citation Agent

Responsibilities:

- Source Attribution
- Citation Validation

---

### Search Optimization Agent

Responsibilities:

- Query Optimization
- Retrieval Optimization

---

# 14. MongoDB Architecture

## Core Collections

users

projects

files

documents

chunks

conversations

agent_metadata

audit_logs

---

## Future Collections

embeddings

knowledge_graph

search_analytics

retrieval_logs

---

# 15. Authentication Architecture

## Current

Authentication Not Implemented

---

## Future

- JWT Authentication
- Refresh Tokens
- Role Based Access Control
- Project Level Permissions

---

# 16. Deployment Architecture

## Development

Frontend Container
↓
Backend Container
↓
MongoDB Container
↓
Redis Container
↓
MinIO Container
↓
Celery Worker Containers

---

## Production

Users
↓
NGINX
↓
Next.js
↓
FastAPI
↓
MongoDB
↓
Redis
↓
MinIO
↓
Azure Blob Storage (future migration from MinIO)

---

## Future Kubernetes Deployment

Ingress
↓
Frontend Pods
↓
Backend Pods
↓
Redis
↓
MongoDB
↓
MinIO / Azure Blob Storage

---

# 17. Monitoring Architecture

Future Components:

- Prometheus
- Grafana
- OpenTelemetry
- Centralized Logging
- Distributed Tracing

---

# 18. Security Architecture

Requirements:

- JWT Authentication
- Input Validation
- Secure File Upload
- File Type Validation
- Rate Limiting
- CORS Protection
- Secret Management

---

# 19. Environment Variables

## Frontend

Application Variables

---

## Backend

Application Variables

Database Variables

Redis Variables

Storage Variables

LLM Variables

---

# 20. Current Phase

Phase 1

Objectives:

- Project Creation
- Project Management
- File Upload
- File Storage
- Metadata Storage

---

# 21. Future Roadmap

## Phase 1

Project Management

File Upload

Knowledge Storage

---

## Phase 2

Knowledge Processing

Search Infrastructure

Chat Interface

---

## Phase 3

Hybrid Retrieval

Citation System

Advanced Search

---

## Phase 4

Multi-Agent Architecture

Knowledge Intelligence

Retrieval Optimization

---

## Phase 5

Azure Deployment

Production Hardening

Monitoring

---

## Phase 6

Kubernetes Deployment

Enterprise Features

Scalability Improvements