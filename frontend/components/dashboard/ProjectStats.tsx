import type { ProjectStats } from "@/types";
import { formatFileSize } from "@/lib/format";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface ProjectStatsProps {
  stats: ProjectStats;
}

export function ProjectStatsCard({ stats }: ProjectStatsProps) {
  const items = [
    { label: "Files Uploaded", value: stats.total_files.toString() },
    { label: "Processed Files", value: stats.processed_files.toString() },
    { label: "Pending Files", value: stats.pending_files.toString() },
    { label: "Total Size", value: formatFileSize(stats.total_size) },
  ];

  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {items.map((item) => (
        <Card key={item.label}>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {item.label}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-semibold">{item.value}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
