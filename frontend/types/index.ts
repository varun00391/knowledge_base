export type FileStatus =
  | "uploaded"
  | "queued"
  | "extracting"
  | "normalizing"
  | "metadata_extracting"
  | "structure_extracting"
  | "chunking"
  | "enriching"
  | "indexing"
  | "completed"
  | "failed";

export interface Project {
  project_id: string;
  name: string;
  description: string;
  created_at: string;
}

export interface ProjectStats {
  total_files: number;
  total_size: number;
  processed_files: number;
  pending_files: number;
}

export interface ProjectDetail extends Project {
  stats: ProjectStats;
}

export interface KnowledgeFile {
  file_id: string;
  project_id: string;
  collection_id: string;
  filename: string;
  file_type: string;
  file_size: number;
  file_hash: string;
  storage_path: string;
  status: FileStatus;
  created_at: string;
  error_message?: string | null;
}

export interface FileUploadResponse {
  uploaded: KnowledgeFile[];
  failed: Array<{ filename: string; error: string }>;
}

export interface ProcessFilesResponse {
  queued: number;
  reused: number;
  skipped: number;
  message: string;
}

export interface CreateProjectPayload {
  name: string;
  description: string;
}

export interface UploadProgressItem {
  id: string;
  filename: string;
  size: number;
  progress: number;
  status: "uploading" | "completed" | "failed";
  error?: string;
}

export interface ChatSource {
  filename: string;
  page?: number;
  section?: string;
  chunk_id?: string;
  display?: string;
}

export interface QueryResponse {
  answer: string;
  citations: Array<{
    document_id: string;
    document_name: string;
    chunk_id: string;
    source_type: string;
    page?: number;
    section?: string;
    display?: string;
  }>;
  sources: ChatSource[];
  chunks_used: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: ChatSource[];
  timestamp: string;
}
