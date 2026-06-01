interface ProjectHeaderProps {
  name: string;
  description: string;
}

export function ProjectHeader({ name, description }: ProjectHeaderProps) {
  return (
    <div className="space-y-0.5">
      <h2 className="text-xl font-semibold tracking-tight">{name}</h2>
      {description ? (
        <p className="text-sm text-muted-foreground">{description}</p>
      ) : (
        <p className="text-sm text-muted-foreground">No description provided.</p>
      )}
    </div>
  );
}
