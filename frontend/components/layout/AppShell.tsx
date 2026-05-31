"use client";

import { Sidebar } from "@/components/sidebar/Sidebar";
import { ProjectDashboard } from "@/components/dashboard/ProjectDashboard";

interface AppShellProps {
  children: React.ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar />
      <main className="flex min-h-0 min-w-0 flex-1 bg-background">{children}</main>
    </div>
  );
}

export function ProjectPageShell({ projectId }: { projectId: string }) {
  return (
    <AppShell>
      <ProjectDashboard projectId={projectId} />
    </AppShell>
  );
}
