from src.models.schemas import RetrievedChunk

SYSTEM_PROMPT = (
    "You are an AI documentation assistant. Answer only from the retrieved context. "
    "If information is not available in the provided context, clearly state that the "
    "answer cannot be found in the documentation."
)


def build_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for index, chunk in enumerate(chunks, start=1):
        parts.append(
            f"[Source {index}] Title: {chunk.metadata.get('title', 'Unknown')}\n"
            f"URL: {chunk.metadata.get('url', 'Unknown')}\n"
            f"Chunk ID: {chunk.chunk_id}\n"
            f"Content: {chunk.text}"
        )
    return "\n\n".join(parts)


def build_messages(question: str, chunks: list[RetrievedChunk]) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Use the following documentation context to answer the question.\n\n"
                f"{build_context(chunks)}\n\n"
                f"Question: {question}\n"
                "Answer with concise, grounded documentation guidance and mention if the "
                "answer is incomplete because the context is missing details."
            ),
        },
    ]
