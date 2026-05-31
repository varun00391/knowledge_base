"use client";

import Link from "next/link";
import { Folder } from "lucide-react";
import type { Project } from "@/types";

interface ProjectListProps {
  projects: Project[];
  selectedProjectId: string | null;
}

export function ProjectList({ projects, selectedProjectId }: ProjectListProps) {
  if (projects.length === 0) {
    return (
      <p className="px-3 py-2 text-sm text-muted-foreground">
        No projects yet. Create one to get started.
      </p>
    );
  }

  return (
    <div className="space-y-1">
      <p className="px-3 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
        Projects
      </p>
      {projects.map((project) => {
        const isActive = project.project_id === selectedProjectId;
        return (
          <Link
            key={project.project_id}
            href={`/projects/${project.project_id}`}
            className={`flex items-center gap-2 rounded-md px-3 py-2 text-sm transition-colors ${
              isActive
                ? "bg-primary text-primary-foreground"
                : "text-foreground hover:bg-muted"
            }`}
          >
            <Folder className="h-4 w-4 shrink-0" />
            <span className="truncate">{project.name}</span>
          </Link>
        );
      })}
    </div>
  );
}
