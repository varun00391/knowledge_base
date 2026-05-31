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
import { ViewContentButton } from "@/components/files/ViewContentButton";

interface FileTableProps {
  files: KnowledgeFile[];
  selectedFileId: string | null;
  onViewFile: (fileId: string) => void;
}

export function FileTable({ files, selectedFileId, onViewFile }: FileTableProps) {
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
            <TableHead className="text-right">Actions</TableHead>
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
              <TableCell className="text-right">
                <ViewContentButton
                  fileId={file.file_id}
                  status={file.status}
                  isActive={selectedFileId === file.file_id}
                  onView={onViewFile}
                />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
