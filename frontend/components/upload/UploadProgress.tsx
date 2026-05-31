import type { UploadProgressItem } from "@/types";
import { formatFileSize } from "@/lib/format";
import { Progress } from "@/components/ui/progress";

interface UploadProgressProps {
  items: UploadProgressItem[];
}

export function UploadProgress({ items }: UploadProgressProps) {
  if (items.length === 0) return null;

  return (
    <div className="space-y-3 rounded-lg border p-4">
      {items.map((item) => (
        <div key={item.id} className="space-y-2">
          <div className="flex items-center justify-between text-sm">
            <span className="font-medium">{item.filename}</span>
            <span className="text-muted-foreground">{formatFileSize(item.size)}</span>
          </div>
          <Progress value={item.progress} className="h-2" />
          <p className="text-xs text-muted-foreground">
            {item.status === "failed"
              ? item.error ?? "Upload failed"
              : `${item.progress}%`}
          </p>
        </div>
      ))}
    </div>
  );
}
