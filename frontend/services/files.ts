import { api } from "@/services/api";
import type { FileExtractedContent } from "@/types/file-content";

export async function fetchFileContent(fileId: string): Promise<FileExtractedContent> {
  const response = await api.get<FileExtractedContent>(`/api/v1/files/${fileId}/content`);
  return response.data;
}
