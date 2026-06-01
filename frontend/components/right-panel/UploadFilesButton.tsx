"use client";

import { useRef, useState } from "react";
import { Upload, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";

interface UploadFilesButtonProps {
  onFilesSelected: (files: File[]) => Promise<void>;
  disabled?: boolean;
}

export function UploadFilesButton({ onFilesSelected, disabled }: UploadFilesButtonProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string | null>(null);

  const handleFiles = async (fileList: FileList | null) => {
    if (!fileList?.length || disabled) return;

    const files = Array.from(fileList);
    setUploadStatus(`Uploading ${files.length} file${files.length > 1 ? "s" : ""}...`);
    setIsUploading(true);

    try {
      await onFilesSelected(files);
      setUploadStatus(`${files.length} file${files.length > 1 ? "s" : ""} uploaded`);
    } catch {
      setUploadStatus("Upload failed");
    } finally {
      setIsUploading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  };

  return (
    <div className="space-y-2">
      <Button
        variant="outline"
        className="w-full justify-start gap-2"
        onClick={() => inputRef.current?.click()}
        disabled={disabled || isUploading}
      >
        {isUploading ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <Upload className="h-4 w-4" />
        )}
        Upload Files
      </Button>
      <input
        ref={inputRef}
        type="file"
        multiple
        className="hidden"
        onChange={(e) => void handleFiles(e.target.files)}
      />
      {uploadStatus && (
        <p className="text-xs text-muted-foreground">{uploadStatus}</p>
      )}
    </div>
  );
}
