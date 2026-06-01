"use client";

import { useEffect, useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { ChatInput } from "@/components/chat/ChatInput";
import { fetchChatMessages } from "@/services/chat";
import { queryProject } from "@/services/query";
import { MessageSquare } from "lucide-react";

interface ChatWindowProps {
  projectId: string;
  projectName: string;
}

export function ChatWindow({ projectId, projectName }: ChatWindowProps) {
  const queryClient = useQueryClient();
  const scrollRef = useRef<HTMLDivElement>(null);

  const {
    data: messages = [],
    isLoading: isLoadingHistory,
    isError: isHistoryError,
  } = useQuery({
    queryKey: ["chat", projectId],
    queryFn: () => fetchChatMessages(projectId),
  });

  const queryMutation = useMutation({
    mutationFn: (content: string) => queryProject(projectId, content),
    onSettled: async () => {
      await queryClient.invalidateQueries({ queryKey: ["chat", projectId] });
    },
  });

  useEffect(() => {
    const scrollContainer = scrollRef.current;
    if (!scrollContainer) return;
    scrollContainer.scrollTop = scrollContainer.scrollHeight;
  }, [messages, queryMutation.isPending]);

  const handleSend = (content: string) => {
    queryMutation.mutate(content);
  };

  const isLoading = isLoadingHistory || queryMutation.isPending;
  const showEmpty = !isLoadingHistory && messages.length === 0 && !queryMutation.isPending;

  return (
    <div className="flex h-full min-h-0 flex-col overflow-hidden">
      <div
        ref={scrollRef}
        className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-4 py-6"
      >
        {isLoadingHistory ? (
          <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
            Loading conversation...
          </div>
        ) : showEmpty ? (
          <ChatEmptyState projectName={projectName} />
        ) : (
          <div className="mx-auto max-w-3xl space-y-6 pb-4">
            {messages.map((message) => (
              <ChatMessage key={message.id} message={message} />
            ))}
            {queryMutation.isPending && (
              <div className="flex gap-3">
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10">
                  <div className="h-4 w-4 animate-pulse rounded-full bg-primary/40" />
                </div>
                <div className="rounded-lg bg-muted px-4 py-2.5">
                  <div className="flex gap-1">
                    <span className="h-2 w-2 animate-bounce rounded-full bg-muted-foreground/40 [animation-delay:0ms]" />
                    <span className="h-2 w-2 animate-bounce rounded-full bg-muted-foreground/40 [animation-delay:150ms]" />
                    <span className="h-2 w-2 animate-bounce rounded-full bg-muted-foreground/40 [animation-delay:300ms]" />
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
        {isHistoryError && (
          <p className="mx-auto mt-4 max-w-md text-center text-sm text-destructive">
            Could not load chat history. Try refreshing the page.
          </p>
        )}
        {queryMutation.isError && messages.length === 0 && (
          <p className="mx-auto mt-4 max-w-md text-center text-sm text-destructive">
            {queryMutation.error instanceof Error
              ? queryMutation.error.message
              : "Failed to get an answer"}
          </p>
        )}
      </div>
      <ChatInput onSend={handleSend} disabled={isLoading} />
    </div>
  );
}

function ChatEmptyState({ projectName }: { projectName: string }) {
  return (
    <div className="flex h-full flex-col items-center justify-center text-center">
      <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-primary/10">
        <MessageSquare className="h-6 w-6 text-primary" />
      </div>
      <h3 className="text-lg font-medium">Welcome to KnowledgeOS</h3>
      <p className="mt-1 max-w-sm text-sm text-muted-foreground">
        Ask questions about your knowledge base in <span className="font-medium">{projectName}</span>.
      </p>
      <p className="mt-4 text-xs text-muted-foreground">
        Try: &quot;Summarize the key concepts&quot; or &quot;What does this document cover?&quot;
      </p>
    </div>
  );
}
