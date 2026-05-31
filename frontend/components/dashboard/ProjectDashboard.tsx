"use client";

import { useEffect, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ProjectHeader } from "@/components/dashboard/ProjectHeader";
import { ProjectStatsCard } from "@/components/dashboard/ProjectStats";
import { FileTable } from "@/components/files/FileTable";
import { ExtractedContentPanel } from "@/components/viewer/ExtractedContentPanel";
import { UploadDropzone } from "@/components/upload/UploadDropzone";
import { ProcessFilesButton } from "@/components/upload/ProcessFilesButton";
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
  const [selectedFileId, setSelectedFileId] = useState<string | null>(null);

  useEffect(() => {
    setSelectedProjectId(projectId);
    setSelectedFileId(null);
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

  const selectedFile = useMemo(
    () => files.find((file) => file.file_id === selectedFileId) ?? null,
    [files, selectedFileId]
  );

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

  const hasUploadedFiles = files.some(
    (file) => file.status === "uploaded" || file.status === "failed"
  );

  return (
    <div className="flex h-full min-h-0">
      <div className="min-w-0 flex-1 overflow-y-auto">
        <div className="space-y-8 p-8">
          <ProjectHeader name={project.name} description={project.description} />
          <ProjectStatsCard stats={project.stats} />

          <section className="space-y-4">
            <h3 className="text-lg font-medium">Upload Files</h3>
            <UploadDropzone
              disabled={uploadMutation.isPending}
              onFilesSelected={async (selectedFiles) => {
                await uploadMutation.mutateAsync(selectedFiles);
              }}
            />
          </section>

          <section className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-medium">Files</h3>
              <ProcessFilesButton
                disabled={!hasUploadedFiles}
                isProcessing={processMutation.isPending}
                onProcess={() => processMutation.mutate()}
              />
            </div>
            <FileTable
              files={files}
              selectedFileId={selectedFileId}
              onViewFile={setSelectedFileId}
            />
            {processMutation.isSuccess && (
              <p className="text-sm text-muted-foreground">{processMutation.data.message}</p>
            )}
            {processMutation.isError && (
              <p className="text-sm text-destructive">{processMutation.error.message}</p>
            )}
          </section>
        </div>
      </div>

      {selectedFileId && (
        <ExtractedContentPanel
          selectedFile={selectedFile}
          onClose={() => setSelectedFileId(null)}
        />
      )}
    </div>
  );
}
