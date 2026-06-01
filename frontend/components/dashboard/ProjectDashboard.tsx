"use client";

import { useEffect } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ProjectHeader } from "@/components/dashboard/ProjectHeader";
import { ChatWindow } from "@/components/chat/ChatWindow";
import { RightPanel } from "@/components/right-panel/RightPanel";
import {
  fetchProject,
  fetchProjectFiles,
  processProjectFiles,
  uploadProjectFiles,
} from "@/services/projects";
import { useProjectStore } from "@/store/projectStore";

interface ProjectDashboardProps {
  projectId: string;
}

export function ProjectDashboard({ projectId }: ProjectDashboardProps) {
  const queryClient = useQueryClient();
  const setSelectedProjectId = useProjectStore((state) => state.setSelectedProjectId);

  useEffect(() => {
    setSelectedProjectId(projectId);
  }, [projectId, setSelectedProjectId]);

  const { data: project, isLoading: projectLoading } = useQuery({
    queryKey: ["project", projectId],
    queryFn: () => fetchProject(projectId),
  });

  const { data: files = [], isLoading: filesLoading } = useQuery({
    queryKey: ["files", projectId],
    queryFn: () => fetchProjectFiles(projectId),
    refetchInterval: (query) => {
      const hasActive = query.state.data?.some((file) =>
        ["queued", "extracting", "normalizing"].includes(file.status)
      );
      return hasActive ? 3000 : false;
    },
  });

  const uploadMutation = useMutation({
    mutationFn: (selectedFiles: File[]) => uploadProjectFiles(projectId, selectedFiles),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["files", projectId] }),
        queryClient.invalidateQueries({ queryKey: ["project", projectId] }),
      ]);
    },
  });

  const processMutation = useMutation({
    mutationFn: () => processProjectFiles(projectId),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["files", projectId] }),
        queryClient.invalidateQueries({ queryKey: ["project", projectId] }),
      ]);
    },
  });

  if (projectLoading || filesLoading) {
    return <div className="p-8 text-sm text-muted-foreground">Loading project...</div>;
  }

  if (!project) {
    return <div className="p-8 text-sm text-destructive">Project not found.</div>;
  }

  const hasProcessableFiles = files.some(
    (file) => file.status === "uploaded" || file.status === "failed"
  );

  return (
    <div className="flex h-full min-h-0 w-full overflow-hidden">
      <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        <div className="shrink-0 border-b px-6 py-4">
          <ProjectHeader name={project.name} description={project.description} />
        </div>
        <div className="min-h-0 flex-1 overflow-hidden">
          <ChatWindow projectId={projectId} projectName={project.name} />
        </div>
      </div>

      <RightPanel
        stats={project.stats}
        files={files}
        onUpload={async (selectedFiles) => {
          await uploadMutation.mutateAsync(selectedFiles);
        }}
        isUploading={uploadMutation.isPending}
        onProcess={() => processMutation.mutate()}
        isProcessing={processMutation.isPending}
        hasProcessableFiles={hasProcessableFiles}
      />
    </div>
  );
}
