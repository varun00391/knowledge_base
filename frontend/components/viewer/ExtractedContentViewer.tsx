interface ExtractedContentViewerProps {
  content: string;
}

export function ExtractedContentViewer({ content }: ExtractedContentViewerProps) {
  return (
    <article className="whitespace-pre-wrap text-sm leading-7 text-foreground">
      {content}
    </article>
  );
}
