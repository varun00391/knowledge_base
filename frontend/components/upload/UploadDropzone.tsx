"use client";

import { useRef } from "react";
import { Upload } from "lucide-react";
import { Button } from "@/components/ui/button";

interface UploadDropzoneProps {
  onFilesSelected: (files: File[]) => Promise<void>;
  disabled?: boolean;
}

/**
 * @deprecated Use UploadFilesButton from right-panel instead.
 * Kept for backward compatibility.
 */
export function UploadDropzone({ onFilesSelected, disabled }: UploadDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFiles = async (fileList: FileList | null) => {
    if (!fileList?.length || disabled) return;
    const files = Array.from(fileList);
    await onFilesSelected(files);
  };

  return (
    <div>
      <Button
        variant="outline"
        className="w-full justify-start gap-2"
        onClick={() => inputRef.current?.click()}
        disabled={disabled}
      >
        <Upload className="h-4 w-4" />
        Upload Files
      </Button>
      <input
        ref={inputRef}
        type="file"
        multiple
        className="hidden"
        onChange={(e) => void handleFiles(e.target.files)}
      />
    </div>
  );
}
