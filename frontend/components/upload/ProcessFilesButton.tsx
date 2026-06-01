"use client";

import { Loader2, Zap } from "lucide-react";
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
    <Button
      variant="outline"
      className="w-full justify-start gap-2"
      onClick={onProcess}
      disabled={disabled || isProcessing}
    >
      {isProcessing ? (
        <Loader2 className="h-4 w-4 animate-spin" />
      ) : (
        <Zap className="h-4 w-4" />
      )}
      Process Files
    </Button>
  );
}
