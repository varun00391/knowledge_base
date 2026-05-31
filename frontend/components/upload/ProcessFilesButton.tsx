"use client";

import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";

interface ProcessFilesButtonProps {
  disabled: boolean;
  isProcessing: boolean;
  onProcess: () => void;
}

export function ProcessFilesButton({
  disabled,
  isProcessing,
  onProcess,
}: ProcessFilesButtonProps) {
  return (
    <Button onClick={onProcess} disabled={disabled || isProcessing}>
      {isProcessing && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
      Process Files
    </Button>
  );
}
