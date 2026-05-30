from src.models.schemas import QueryResponse, SourceReference


class RagPipeline:
    def __init__(self, embedder, vector_store, llm_client, default_namespace: str) -> None:
        self.embedder = embedder
        self.vector_store = vector_store
        self.llm_client = llm_client
        self.default_namespace = default_namespace

    async def answer(self, question: str, top_k: int, namespace: str | None) -> QueryResponse:
        target_namespace = namespace or self.default_namespace
        question_vector = self.embedder.embed_query(question)
        results = await self.vector_store.query(
            namespace=target_namespace,
            vector=question_vector,
            top_k=top_k,
        )
        if not results:
            return QueryResponse(
                answer="The answer cannot be found in the indexed documentation context.",
                sources=[],
                namespace=target_namespace,
            )
        answer = await self.llm_client.answer(question=question, chunks=results)
        sources = [
            SourceReference(
                url=item.metadata["url"],
                title=item.metadata.get("title"),
                chunk_id=item.chunk_id,
                source=item.metadata["source"],
                timestamp=item.metadata["timestamp"],
                score=item.score,
                excerpt=item.text[:280],
            )
            for item in results
        ]
        return QueryResponse(answer=answer, sources=sources, namespace=target_namespace)
