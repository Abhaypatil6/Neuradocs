import json
from pathlib import Path
from typing import Any


class MetadataStore:
    def __init__(self, base_path: str) -> None:
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.documents_file = self.base_path / "documents.json"
        self.chunks_file = self.base_path / "chunks.json"
        self._ensure_files()

    def _ensure_files(self) -> None:
        if not self.documents_file.exists():
            self.documents_file.write_text("[]", encoding="utf-8")
        if not self.chunks_file.exists():
            self.chunks_file.write_text("[]", encoding="utf-8")

    def _read_json(self, path: Path) -> list[dict[str, Any]]:
        return json.loads(path.read_text(encoding="utf-8"))

    def _write_json(self, path: Path, payload: list[dict[str, Any]]) -> None:
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def save_document(self, document: dict[str, Any]) -> None:
        documents = self._read_json(self.documents_file)
        documents.append(document)
        self._write_json(self.documents_file, documents)

    def save_chunks(self, chunks: list[dict[str, Any]]) -> None:
        stored = self._read_json(self.chunks_file)
        stored.extend(chunks)
        self._write_json(self.chunks_file, stored)

    def list_documents(self) -> list[dict[str, Any]]:
        return self._read_json(self.documents_file)

    def list_chunks(self) -> list[dict[str, Any]]:
        return self._read_json(self.chunks_file)

    def stats(self) -> dict[str, Any]:
        documents = self.list_documents()
        chunks = self.list_chunks()
        namespaces = sorted({item.get("namespace", "default") for item in documents + chunks})
        return {
            "documents": len(documents),
            "chunks": len(chunks),
            "namespaces": namespaces,
        }
