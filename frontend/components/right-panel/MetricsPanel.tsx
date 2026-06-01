import type { ProjectStats } from "@/types";
import { formatFileSize } from "@/lib/format";
import { FileText, CheckCircle, Clock, HardDrive } from "lucide-react";

interface MetricsPanelProps {
  stats: ProjectStats;
}

export function MetricsPanel({ stats }: MetricsPanelProps) {
  const items = [
    { label: "Files", value: stats.total_files.toString(), icon: FileText },
    { label: "Processed", value: stats.processed_files.toString(), icon: CheckCircle },
    { label: "Pending", value: stats.pending_files.toString(), icon: Clock },
    { label: "Size", value: formatFileSize(stats.total_size), icon: HardDrive },
  ];

  return (
    <div className="grid grid-cols-2 gap-2">
      {items.map((item) => (
        <div
          key={item.label}
          className="rounded-lg border bg-background p-3"
        >
          <div className="flex items-center gap-1.5">
            <item.icon className="h-3.5 w-3.5 text-muted-foreground" />
            <span className="text-xs text-muted-foreground">{item.label}</span>
          </div>
          <p className="mt-1 text-lg font-semibold">{item.value}</p>
        </div>
      ))}
    </div>
  );
}
