import type { FileStatus } from "@/types";
import { formatFileType } from "@/lib/format";
import { StatusBadge } from "@/components/files/StatusBadge";

interface ExtractedContentHeaderProps {
  fileName: string;
  fileType: string;
  status: FileStatus;
}

export function ExtractedContentHeader({
  fileName,
  fileType,
  status,
}: ExtractedContentHeaderProps) {
  return (
    <div className="space-y-2 border-b pb-4">
      <h3 className="text-lg font-semibold leading-tight">{fileName}</h3>
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <span>{formatFileType(fileType)}</span>
        <span>|</span>
        <StatusBadge status={status} />
      </div>
    </div>
  );
}
