"use client";

import { useCallback, useRef, useState } from "react";
import { Upload } from "lucide-react";
import { Button } from "@/components/ui/button";
import type { UploadProgressItem } from "@/types";
import { UploadProgress } from "@/components/upload/UploadProgress";

interface UploadDropzoneProps {
  onFilesSelected: (files: File[]) => Promise<void>;
  disabled?: boolean;
}

export function UploadDropzone({ onFilesSelected, disabled }: UploadDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploadItems, setUploadItems] = useState<UploadProgressItem[]>([]);

  const handleFiles = useCallback(
    async (fileList: FileList | null) => {
      if (!fileList?.length || disabled) return;

      const files = Array.from(fileList);
      const initialItems: UploadProgressItem[] = files.map((file) => ({
        id: `${file.name}-${file.size}-${file.lastModified}`,
        filename: file.name,
        size: file.size,
        progress: 0,
        status: "uploading",
      }));
      setUploadItems(initialItems);

      try {
        await onFilesSelected(files);
        setUploadItems((items) =>
          items.map((item) => ({ ...item, progress: 100, status: "completed" }))
        );
      } catch (error) {
        const message = error instanceof Error ? error.message : "Upload failed";
        setUploadItems((items) =>
          items.map((item) => ({ ...item, status: "failed", error: message }))
        );
      }
    },
    [disabled, onFilesSelected]
  );

  return (
    <div className="space-y-4">
      <div
        role="button"
        tabIndex={0}
        onKeyDown={(event) => {
          if (event.key === "Enter" || event.key === " ") inputRef.current?.click();
        }}
        onDragOver={(event) => {
          event.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={(event) => {
          event.preventDefault();
          setIsDragging(false);
          void handleFiles(event.dataTransfer.files);
        }}
        onClick={() => inputRef.current?.click()}
        className={`flex min-h-[220px] cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-8 transition-colors ${
          isDragging
            ? "border-primary bg-primary/5"
            : "border-muted-foreground/25 hover:border-primary/50 hover:bg-muted/30"
        } ${disabled ? "pointer-events-none opacity-50" : ""}`}
      >
        <Upload className="mb-4 h-10 w-10 text-muted-foreground" />
        <p className="text-lg font-medium">Drag & Drop Files Here</p>
        <p className="my-2 text-sm text-muted-foreground">OR</p>
        <Button type="button" variant="secondary">
          Upload Files
        </Button>
        <p className="mt-4 text-xs text-muted-foreground">
          PDF, DOCX, PPTX, XLSX, TXT, MD, Images, Audio, Video
        </p>
        <input
          ref={inputRef}
          type="file"
          multiple
          className="hidden"
          onChange={(event) => void handleFiles(event.target.files)}
        />
      </div>
      <UploadProgress items={uploadItems} />
    </div>
  );
}
