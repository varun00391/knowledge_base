import type { FileStatus } from "@/types";
import { Badge } from "@/components/ui/badge";

const statusStyles: Record<FileStatus, string> = {
  uploaded: "bg-muted text-muted-foreground",
  queued: "bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-200",
  extracting: "bg-orange-100 text-orange-800 dark:bg-orange-950 dark:text-orange-200",
  normalizing: "bg-purple-100 text-purple-800 dark:bg-purple-950 dark:text-purple-200",
  metadata_extracting: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200",
  structure_extracting: "bg-cyan-100 text-cyan-800 dark:bg-cyan-950 dark:text-cyan-200",
  chunking: "bg-indigo-100 text-indigo-800 dark:bg-indigo-950 dark:text-indigo-200",
  enriching: "bg-violet-100 text-violet-800 dark:bg-violet-950 dark:text-violet-200",
  indexing: "bg-teal-100 text-teal-800 dark:bg-teal-950 dark:text-teal-200",
  completed: "bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-200",
  failed: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200",
};

const statusLabels: Record<FileStatus, string> = {
  uploaded: "Uploaded",
  queued: "Queued",
  extracting: "Extracting",
  normalizing: "Normalizing",
  metadata_extracting: "Extracting Metadata",
  structure_extracting: "Extracting Structure",
  chunking: "Chunking",
  enriching: "Enriching",
  indexing: "Indexing",
  completed: "Completed",
  failed: "Failed",
};

interface StatusBadgeProps {
  status: FileStatus;
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <Badge variant="secondary" className={statusStyles[status]}>
      {statusLabels[status]}
    </Badge>
  );
}
