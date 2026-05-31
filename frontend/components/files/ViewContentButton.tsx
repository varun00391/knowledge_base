"use client";

import { Button } from "@/components/ui/button";
import type { FileStatus } from "@/types";

interface ViewContentButtonProps {
  fileId: string;
  status: FileStatus;
  isActive: boolean;
  onView: (fileId: string) => void;
}

export function ViewContentButton({
  fileId,
  status,
  isActive,
  onView,
}: ViewContentButtonProps) {
  const isCompleted = status === "completed";

  return (
    <Button
      type="button"
      variant={isActive ? "default" : "outline"}
      size="sm"
      disabled={!isCompleted}
      onClick={() => onView(fileId)}
    >
      View
    </Button>
  );
}
