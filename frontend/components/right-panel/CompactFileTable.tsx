import type { KnowledgeFile } from "@/types";
import { formatFileSize } from "@/lib/format";
import { StatusBadge } from "@/components/files/StatusBadge";

interface CompactFileTableProps {
  files: KnowledgeFile[];
}

export function CompactFileTable({ files }: CompactFileTableProps) {
  if (files.length === 0) {
    return (
      <div className="rounded-lg border border-dashed p-4 text-center text-xs text-muted-foreground">
        No files uploaded yet.
      </div>
    );
  }

  return (
    <div className="max-h-[320px] overflow-y-auto rounded-lg border">
      <table className="w-full text-xs">
        <thead className="sticky top-0 bg-muted/50">
          <tr className="border-b">
            <th className="px-3 py-2 text-left font-medium">File</th>
            <th className="px-3 py-2 text-left font-medium">Size</th>
            <th className="px-3 py-2 text-left font-medium">Status</th>
          </tr>
        </thead>
        <tbody>
          {files.map((file) => (
            <tr key={file.file_id} className="border-b last:border-0">
              <td className="max-w-[120px] truncate px-3 py-2 font-medium" title={file.filename}>
                {file.filename}
              </td>
              <td className="whitespace-nowrap px-3 py-2 text-muted-foreground">
                {formatFileSize(file.file_size)}
              </td>
              <td className="px-3 py-2">
                <StatusBadge status={file.status} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
