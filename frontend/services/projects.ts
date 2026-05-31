import { api } from "@/services/api";
import type {
  CreateProjectPayload,
  FileUploadResponse,
  KnowledgeFile,
  ProcessFilesResponse,
  Project,
  ProjectDetail,
} from "@/types";

export async function fetchProjects(search?: string): Promise<Project[]> {
  const response = await api.get<Project[]>("/api/v1/projects", {
    params: search ? { search } : undefined,
  });
  return response.data;
}

export async function createProject(payload: CreateProjectPayload): Promise<Project> {
  const response = await api.post<Project>("/api/v1/projects", payload);
  return response.data;
}

export async function fetchProject(projectId: string): Promise<ProjectDetail> {
  const response = await api.get<ProjectDetail>(`/api/v1/projects/${projectId}`);
  return response.data;
}

export async function fetchProjectFiles(projectId: string): Promise<KnowledgeFile[]> {
  const response = await api.get<KnowledgeFile[]>(
    `/api/v1/projects/${projectId}/files`
  );
  return response.data;
}

export async function uploadProjectFiles(
  projectId: string,
  files: File[],
  onProgress?: (filename: string, progress: number) => void
): Promise<FileUploadResponse> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));

  const response = await api.post<FileUploadResponse>(
    `/api/v1/projects/${projectId}/files`,
    formData,
    {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (event) => {
        if (!event.total || !onProgress) return;
        const progress = Math.round((event.loaded / event.total) * 100);
        files.forEach((file) => onProgress(file.name, progress));
      },
    }
  );
  return response.data;
}

export async function processProjectFiles(
  projectId: string
): Promise<ProcessFilesResponse> {
  const response = await api.post<ProcessFilesResponse>(
    `/api/v1/projects/${projectId}/files/process`
  );
  return response.data;
}
