"use client";

import { useMemo, useState } from "react";
import { Plus, Search } from "lucide-react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ProjectList } from "@/components/sidebar/ProjectList";
import { NewProjectDialog } from "@/components/sidebar/NewProjectDialog";
import { createProject, fetchProjects } from "@/services/projects";
import { useProjectStore } from "@/store/projectStore";

export function Sidebar() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const selectedProjectId = useProjectStore((state) => state.selectedProjectId);
  const [search, setSearch] = useState("");
  const [dialogOpen, setDialogOpen] = useState(false);

  const { data: projects = [] } = useQuery({
    queryKey: ["projects", search],
    queryFn: () => fetchProjects(search || undefined),
  });

  const createMutation = useMutation({
    mutationFn: createProject,
    onSuccess: async (project) => {
      await queryClient.invalidateQueries({ queryKey: ["projects"] });
      router.push(`/projects/${project.project_id}`);
    },
  });

  const filteredProjects = useMemo(() => {
    if (!search.trim()) return projects;
    const term = search.toLowerCase();
    return projects.filter((project) => project.name.toLowerCase().includes(term));
  }, [projects, search]);

  return (
    <>
      <aside className="flex h-screen w-[260px] shrink-0 flex-col border-r bg-background">
        <div className="border-b px-4 py-5">
          <h1 className="text-lg font-semibold tracking-tight">KnowledgeOS</h1>
        </div>

        <div className="space-y-3 p-4">
          <Button className="w-full justify-start gap-2" onClick={() => setDialogOpen(true)}>
            <Plus className="h-4 w-4" />
            New Project
          </Button>

          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search Projects..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              className="pl-9"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto px-2 pb-4">
          <ProjectList projects={filteredProjects} selectedProjectId={selectedProjectId} />
        </div>
      </aside>

      <NewProjectDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        onSubmit={async (values) => {
          await createMutation.mutateAsync(values);
        }}
        isSubmitting={createMutation.isPending}
      />
    </>
  );
}
