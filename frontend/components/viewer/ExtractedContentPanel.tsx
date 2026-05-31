"use client";

import { useQuery } from "@tanstack/react-query";
import { X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { ExtractedContentHeader } from "@/components/viewer/ExtractedContentHeader";
import { ExtractedContentViewer } from "@/components/viewer/ExtractedContentViewer";
import { fetchFileContent } from "@/services/files";
import type { KnowledgeFile } from "@/types";

interface ExtractedContentPanelProps {
  selectedFile: KnowledgeFile | null;
  onClose: () => void;
}

export function ExtractedContentPanel({
  selectedFile,
  onClose,
}: ExtractedContentPanelProps) {
  const fileId = selectedFile?.file_id ?? null;

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["file-content", fileId],
    queryFn: () => fetchFileContent(fileId!),
    enabled: fileId !== null && selectedFile?.status === "completed",
  });

  return (
    <aside className="flex h-full w-[45%] min-w-[360px] max-w-[640px] shrink-0 flex-col border-l bg-background">
      <div className="flex items-center justify-between border-b px-6 py-4">
        <p className="text-sm font-medium text-muted-foreground">Extracted Content</p>
        <Button type="button" variant="ghost" size="icon" onClick={onClose} aria-label="Close panel">
          <X className="h-4 w-4" />
        </Button>
      </div>

      <div className="flex-1 overflow-y-auto px-6 py-6">
        {!selectedFile ? (
          <p className="text-sm text-muted-foreground">
            Select a file to view extracted content.
          </p>
        ) : isLoading ? (
          <div className="space-y-4">
            <p className="text-sm text-muted-foreground">Loading extracted content...</p>
            <Skeleton className="h-6 w-3/4" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-5/6" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-4/5" />
          </div>
        ) : isError ? (
          <p className="text-sm text-destructive">
            {error instanceof Error ? error.message : "Failed to load extracted content."}
          </p>
        ) : data ? (
          <div className="space-y-6">
            <ExtractedContentHeader
              fileName={data.file_name}
              fileType={selectedFile.file_type}
              status={data.status}
            />
            <ExtractedContentViewer content={data.content} />
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">
            Extracted content is not available for this file.
          </p>
        )}
      </div>
    </aside>
  );
}
