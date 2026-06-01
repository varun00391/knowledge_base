"""Assemble final LLM prompt from retrieved chunks and citations."""

from app.services.rag.models import Citation, RetrievedChunk

SYSTEM_INSTRUCTIONS = """You are KnowledgeOS, an enterprise knowledge assistant.
Answer ONLY using the provided context. If the context is insufficient, say so clearly.
Include inline citations using [n] markers matching the source indices in the context.
Do not invent facts, page numbers, or document names."""


def assemble_context(
    query: str,
    chunks: list[RetrievedChunk],
    citations: list[Citation],
) -> tuple[str, str]:
    context_blocks: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        cite = chunk.citation()
        header = f"[{i}] {cite.to_display()}"
        context_blocks.append(f"{header}\n{chunk.content.strip()}")

    retrieved_context = "\n\n".join(context_blocks)

    source_refs = "\n".join(
        f"[{i + 1}] {c.to_display()}" for i, c in enumerate(citations[: len(chunks)])
    )

    user_prompt = f"""## Retrieved Context
{retrieved_context}

## Source References
{source_refs}

## User Question
{query}

Provide a clear, well-structured answer with [n] citations where n matches the context indices."""

    return SYSTEM_INSTRUCTIONS, user_prompt
