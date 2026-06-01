import type { ChatMessage as ChatMessageType } from "@/types";
import { SourceList } from "@/components/chat/SourceList";
import { MarkdownContent } from "@/components/chat/MarkdownContent";
import { User, Bot } from "lucide-react";

interface ChatMessageProps {
  message: ChatMessageType;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === "user";

  return (
    <div className={`flex gap-3 ${isUser ? "justify-end" : ""}`}>
      {!isUser && (
        <div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10">
          <Bot className="h-4 w-4 text-primary" />
        </div>
      )}
      <div className={`space-y-2 ${isUser ? "max-w-[75%] text-right" : "min-w-0 flex-1"}`}>
        {isUser ? (
          <div className="inline-block rounded-2xl bg-primary px-4 py-2.5 text-left text-sm leading-relaxed text-primary-foreground">
            <p className="whitespace-pre-wrap">{message.content}</p>
          </div>
        ) : (
          <div className="rounded-2xl bg-muted/60 px-4 py-3 text-sm text-foreground">
            <MarkdownContent content={message.content} />
          </div>
        )}
        {!isUser && message.sources && message.sources.length > 0 && (
          <SourceList sources={message.sources} />
        )}
      </div>
      {isUser && (
        <div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-muted">
          <User className="h-4 w-4 text-muted-foreground" />
        </div>
      )}
    </div>
  );
}
