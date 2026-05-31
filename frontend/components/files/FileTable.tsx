import type { KnowledgeFile } from "@/types";
import { formatDate, formatFileSize, formatFileType } from "@/lib/format";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { StatusBadge } from "@/components/files/StatusBadge";

interface FileTableProps {
  files: KnowledgeFile[];
}

export function FileTable({ files }: FileTableProps) {
  if (files.length === 0) {
    return (
      <div className="rounded-lg border border-dashed p-8 text-center text-sm text-muted-foreground">
        No files uploaded yet. Use the upload zone above to add documents.
      </div>
    );
  }

  return (
    <div className="rounded-lg border">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>File Name</TableHead>
            <TableHead>Type</TableHead>
            <TableHead>Size</TableHead>
            <TableHead>Uploaded</TableHead>
            <TableHead>Status</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {files.map((file) => (
            <TableRow key={file.file_id}>
              <TableCell className="font-medium">{file.filename}</TableCell>
              <TableCell>{formatFileType(file.file_type)}</TableCell>
              <TableCell>{formatFileSize(file.file_size)}</TableCell>
              <TableCell>{formatDate(file.created_at)}</TableCell>
              <TableCell>
                <StatusBadge status={file.status} />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
