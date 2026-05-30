from pinecone import Pinecone, ServerlessSpec

from src.core.config import Settings
from src.core.vectorstore.base import VectorStore
from src.models.schemas import RetrievedChunk


class PineconeVectorStore(VectorStore):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if not settings.pinecone_api_key:
            raise ValueError("Pinecone API key is required for Pinecone backend")
        self.client = Pinecone(api_key=settings.pinecone_api_key)
        self._ensure_index()
        self.index = self.client.Index(settings.pinecone_index_name)

    def _ensure_index(self) -> None:
        try:
            existing = set(self.client.list_indexes().names())
        except AttributeError:
            existing = {item["name"] for item in self.client.list_indexes()}
        if self.settings.pinecone_index_name not in existing:
            self.client.create_index(
                name=self.settings.pinecone_index_name,
                dimension=384,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud=self.settings.pinecone_cloud,
                    region=self.settings.pinecone_region,
                ),
            )

    async def upsert(
        self,
        namespace: str,
        vectors: list[tuple[str, list[float], dict]],
    ) -> None:
        payload = [{"id": item[0], "values": item[1], "metadata": item[2]} for item in vectors]
        self.index.upsert(vectors=payload, namespace=namespace)

    async def query(
        self,
        namespace: str,
        vector: list[float],
        top_k: int,
    ) -> list[RetrievedChunk]:
        response = self.index.query(
            namespace=namespace,
            vector=vector,
            top_k=top_k,
            include_metadata=True,
        )
        return [
            RetrievedChunk(
                chunk_id=match["id"],
                text=match["metadata"]["text"],
                metadata=match["metadata"],
                score=float(match["score"]),
            )
            for match in response["matches"]
        ]

    async def vector_count(self, namespace: str | None = None) -> int:
        stats = self.index.describe_index_stats()
        if namespace is None:
            return int(stats["total_vector_count"])
        return int(stats.get("namespaces", {}).get(namespace, {}).get("vector_count", 0))
