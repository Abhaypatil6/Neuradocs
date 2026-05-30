from datetime import datetime, timezone
from hashlib import sha256

from src.core.ingestion.chunker import SemanticChunker
from src.core.ingestion.cleaner import HtmlCleaner
from src.core.ingestion.crawler import WebCrawler
from src.models.schemas import DocumentChunk, IngestResponse, IngestedDocument
from src.services.metadata_store import MetadataStore
from src.services.raw_document_store import RawDocumentStore


class IngestionService:
    def __init__(
        self,
        crawler: WebCrawler,
        cleaner: HtmlCleaner,
        chunker: SemanticChunker,
        embedder,
        vector_store,
        raw_store: RawDocumentStore,
        metadata_store: MetadataStore,
        default_namespace: str,
    ) -> None:
        self.crawler = crawler
        self.cleaner = cleaner
        self.chunker = chunker
        self.embedder = embedder
        self.vector_store = vector_store
        self.raw_store = raw_store
        self.metadata_store = metadata_store
        self.default_namespace = default_namespace

    async def ingest(self, urls: list[str], namespace: str | None = None) -> IngestResponse:
        target_namespace = namespace or self.default_namespace
        indexed_documents: list[IngestedDocument] = []
        indexed_chunks_total = 0

        for url in urls:
            crawled = await self.crawler.fetch(url)
            cleaned_text = self.cleaner.clean(crawled.html)
            raw_path = self.raw_store.save(url=url, html=crawled.html, text=cleaned_text)
            chunks = self.chunker.split(cleaned_text)
            vectors = self.embedder.embed_texts(chunks)
            timestamp = datetime.now(timezone.utc).isoformat()

            chunk_models: list[DocumentChunk] = []
            upsert_records: list[tuple[str, list[float], dict]] = []

            for index, (chunk_text, vector) in enumerate(zip(chunks, vectors), start=1):
                chunk_id = sha256(f"{url}:{index}:{chunk_text}".encode("utf-8")).hexdigest()
                chunk = DocumentChunk(
                    chunk_id=chunk_id,
                    text=chunk_text,
                    url=url,
                    title=crawled.title,
                    namespace=target_namespace,
                    source=raw_path,
                    timestamp=timestamp,
                    chunk_index=index,
                )
                chunk_models.append(chunk)
                upsert_records.append(
                    (
                        chunk.chunk_id,
                        vector,
                        {
                            "text": chunk.text,
                            "url": chunk.url,
                            "title": chunk.title,
                            "chunk_id": chunk.chunk_id,
                            "source": chunk.source,
                            "timestamp": chunk.timestamp,
                            "chunk_index": chunk.chunk_index,
                        },
                    )
                )

            await self.vector_store.upsert(target_namespace, upsert_records)

            self.metadata_store.save_document(
                {
                    "url": url,
                    "title": crawled.title,
                    "namespace": target_namespace,
                    "chunks_indexed": len(chunk_models),
                    "source": raw_path,
                    "ingested_at": timestamp,
                }
            )
            self.metadata_store.save_chunks([chunk.model_dump() for chunk in chunk_models])

            indexed_documents.append(
                IngestedDocument(
                    url=url,
                    title=crawled.title,
                    chunks_indexed=len(chunk_models),
                    namespace=target_namespace,
                    ingested_at=datetime.fromisoformat(timestamp),
                )
            )
            indexed_chunks_total += len(chunk_models)

        return IngestResponse(
            indexed_documents=len(indexed_documents),
            indexed_chunks=indexed_chunks_total,
            namespace=target_namespace,
            documents=indexed_documents,
        )
