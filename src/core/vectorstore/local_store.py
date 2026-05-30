import json
from pathlib import Path

import numpy as np

from src.core.vectorstore.base import VectorStore
from src.models.schemas import RetrievedChunk


class LocalVectorStore(VectorStore):
    def __init__(self, storage_path: str) -> None:
        self.storage_file = Path(storage_path) / "local_vectors.json"
        self.storage_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_file.exists():
            self.storage_file.write_text("[]", encoding="utf-8")

    def _read(self) -> list[dict]:
        return json.loads(self.storage_file.read_text(encoding="utf-8"))

    def _write(self, records: list[dict]) -> None:
        self.storage_file.write_text(json.dumps(records), encoding="utf-8")

    async def upsert(
        self,
        namespace: str,
        vectors: list[tuple[str, list[float], dict]],
    ) -> None:
        records = self._read()
        by_id = {(item["namespace"], item["id"]): item for item in records}
        for vector_id, values, metadata in vectors:
            by_id[(namespace, vector_id)] = {
                "id": vector_id,
                "namespace": namespace,
                "values": values,
                "metadata": metadata,
            }
        self._write(list(by_id.values()))

    async def query(
        self,
        namespace: str,
        vector: list[float],
        top_k: int,
    ) -> list[RetrievedChunk]:
        query_vector = np.array(vector)
        records = [item for item in self._read() if item["namespace"] == namespace]
        scored: list[RetrievedChunk] = []
        for item in records:
            record_vector = np.array(item["values"])
            denominator = float(np.linalg.norm(query_vector) * np.linalg.norm(record_vector))
            score = float(np.dot(query_vector, record_vector) / denominator) if denominator else 0.0
            scored.append(
                RetrievedChunk(
                    chunk_id=item["id"],
                    text=item["metadata"]["text"],
                    metadata=item["metadata"],
                    score=score,
                )
            )
        return sorted(scored, key=lambda row: row.score, reverse=True)[:top_k]

    async def vector_count(self, namespace: str | None = None) -> int:
        records = self._read()
        if namespace is None:
            return len(records)
        return len([item for item in records if item["namespace"] == namespace])
