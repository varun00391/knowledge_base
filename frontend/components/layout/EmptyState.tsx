"use client";

import { useState } from "react";
import { Sidebar } from "@/components/sidebar/Sidebar";
import { NewProjectDialog } from "@/components/sidebar/NewProjectDialog";
import { Button } from "@/components/ui/button";
import { createProject } from "@/services/projects";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { MessageSquare } from "lucide-react";

export function EmptyState() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [dialogOpen, setDialogOpen] = useState(false);

  const createMutation = useMutation({
    mutationFn: createProject,
    onSuccess: async (project) => {
      await queryClient.invalidateQueries({ queryKey: ["projects"] });
      router.push(`/projects/${project.project_id}`);
    },
  });

  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex flex-1 items-center justify-center bg-muted/20">
        <div className="max-w-md space-y-4 text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-primary/10">
            <MessageSquare className="h-6 w-6 text-primary" />
          </div>
          <h2 className="text-3xl font-semibold">Welcome to KnowledgeOS</h2>
          <p className="text-muted-foreground">
            Create a project and upload documents to start asking questions about your knowledge base.
          </p>
          <Button onClick={() => setDialogOpen(true)}>Create Project</Button>
        </div>
      </main>
      <NewProjectDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        onSubmit={async (values) => {
          await createMutation.mutateAsync(values);
        }}
        isSubmitting={createMutation.isPending}
      />
    </div>
  );
}
