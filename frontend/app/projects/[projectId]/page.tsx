import { ProjectPageShell } from "@/components/layout/AppShell";

interface ProjectPageProps {
  params: Promise<{ projectId: string }>;
}

export default async function ProjectPage({ params }: ProjectPageProps) {
  const { projectId } = await params;
  return <ProjectPageShell projectId={projectId} />;
}
