import { api } from "@/services/api";
import type { QueryResponse } from "@/types";

export async function queryProject(
  projectId: string,
  query: string
): Promise<QueryResponse> {
  const response = await api.post<QueryResponse>(
    `/api/v1/projects/${projectId}/query`,
    { query }
  );
  return response.data;
}
