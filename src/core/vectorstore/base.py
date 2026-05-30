from abc import ABC, abstractmethod

from src.models.schemas import RetrievedChunk


class VectorStore(ABC):
    @abstractmethod
    async def upsert(
        self,
        namespace: str,
        vectors: list[tuple[str, list[float], dict]],
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def query(
        self,
        namespace: str,
        vector: list[float],
        top_k: int,
    ) -> list[RetrievedChunk]:
        raise NotImplementedError

    @abstractmethod
    async def vector_count(self, namespace: str | None = None) -> int:
        raise NotImplementedError
