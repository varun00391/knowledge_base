import type { ChatSource } from "@/types";
import { FileText } from "lucide-react";

interface SourceListProps {
  sources: ChatSource[];
}

export function SourceList({ sources }: SourceListProps) {
  return (
    <div className="flex flex-wrap gap-2 pt-1">
      {sources.map((source, index) => (
        <div
          key={`${source.filename}-${index}`}
          className="inline-flex items-center gap-1.5 rounded-md border bg-background px-2.5 py-1 text-xs text-muted-foreground"
        >
          <FileText className="h-3 w-3" />
          <span>{source.display ?? source.filename}</span>
          {!source.display && source.page && (
            <span className="text-muted-foreground/60">p.{source.page}</span>
          )}
        </div>
      ))}
    </div>
  );
}
