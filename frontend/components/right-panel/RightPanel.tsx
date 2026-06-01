"use client";

import type { KnowledgeFile, ProjectStats } from "@/types";
import { MetricsPanel } from "@/components/right-panel/MetricsPanel";
import { UploadFilesButton } from "@/components/right-panel/UploadFilesButton";
import { ProcessFilesButton } from "@/components/upload/ProcessFilesButton";
import { CompactFileTable } from "@/components/right-panel/CompactFileTable";

interface RightPanelProps {
  stats: ProjectStats;
  files: KnowledgeFile[];
  onUpload: (files: File[]) => Promise<void>;
  isUploading: boolean;
  onProcess: () => void;
  isProcessing: boolean;
  hasProcessableFiles: boolean;
}

export function RightPanel({
  stats,
  files,
  onUpload,
  isUploading,
  onProcess,
  isProcessing,
  hasProcessableFiles,
}: RightPanelProps) {
  return (
    <aside className="flex h-full w-[340px] shrink-0 flex-col gap-5 overflow-y-auto border-l bg-background p-4">
      <section>
        <h4 className="mb-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
          Metrics
        </h4>
        <MetricsPanel stats={stats} />
      </section>

      <section className="space-y-2">
        <h4 className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
          Manage Files
        </h4>
        <UploadFilesButton onFilesSelected={onUpload} disabled={isUploading} />
        <ProcessFilesButton
          disabled={!hasProcessableFiles}
          isProcessing={isProcessing}
          onProcess={onProcess}
        />
      </section>

      <section className="flex min-h-0 flex-1 flex-col">
        <h4 className="mb-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
          Files ({files.length})
        </h4>
        <CompactFileTable files={files} />
      </section>
    </aside>
  );
}
