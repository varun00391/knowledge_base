import type { FileStatus } from "@/types";
import { Badge } from "@/components/ui/badge";

const statusStyles: Record<FileStatus, string> = {
  uploaded: "bg-muted text-muted-foreground",
  queued: "bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-200",
  extracting: "bg-orange-100 text-orange-800 dark:bg-orange-950 dark:text-orange-200",
  normalizing: "bg-purple-100 text-purple-800 dark:bg-purple-950 dark:text-purple-200",
  completed: "bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-200",
  failed: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200",
};

const statusLabels: Record<FileStatus, string> = {
  uploaded: "Uploaded",
  queued: "Queued",
  extracting: "Extracting",
  normalizing: "Normalizing",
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
