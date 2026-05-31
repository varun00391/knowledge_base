"use client";

import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { EmptyState } from "@/components/layout/EmptyState";
import { fetchProjects } from "@/services/projects";

export default function HomePage() {
  const router = useRouter();
  const { data: projects, isLoading } = useQuery({
    queryKey: ["projects"],
    queryFn: () => fetchProjects(),
  });

  useEffect(() => {
    if (!isLoading && projects && projects.length > 0) {
      router.replace(`/projects/${projects[0].project_id}`);
    }
  }, [isLoading, projects, router]);

  if (isLoading) {
    return <div className="flex h-screen items-center justify-center">Loading...</div>;
  }

  if (!projects?.length) {
    return <EmptyState />;
  }

  return <div className="flex h-screen items-center justify-center">Redirecting...</div>;
}
