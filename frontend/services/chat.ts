import { api } from "@/services/api";
import type { ChatMessage } from "@/types";

interface ChatHistoryResponse {
  project_id: string;
  messages: Array<{
    id: string;
    role: "user" | "assistant";
    content: string;
    sources?: ChatMessage["sources"];
    timestamp: string;
  }>;
}

export async function fetchChatMessages(projectId: string): Promise<ChatMessage[]> {
  const response = await api.get<ChatHistoryResponse>(
    `/api/v1/projects/${projectId}/chat/messages`
  );
  return response.data.messages.map((message) => ({
    id: message.id,
    role: message.role,
    content: message.content,
    sources: message.sources,
    timestamp:
      typeof message.timestamp === "string"
        ? message.timestamp
        : new Date(message.timestamp).toISOString(),
  }));
}
