from src.core.config import Settings
from src.core.embeddings.local_embedding import LocalEmbeddingProvider
from src.core.ingestion.chunker import SemanticChunker
from src.core.ingestion.cleaner import HtmlCleaner
from src.core.ingestion.crawler import WebCrawler
from src.core.llm.groq_client import GroqClient
from src.core.rag.pipeline import RagPipeline
from src.core.vectorstore.factory import build_vector_store
from src.services.ingestion_service import IngestionService
from src.services.metadata_store import MetadataStore
from src.services.raw_document_store import RawDocumentStore
from src.services.stats_service import StatsService


class ServiceContainer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.metadata_store = MetadataStore(settings.metadata_storage_path)
        self.raw_store = RawDocumentStore(settings.raw_storage_path)
        self.crawler = WebCrawler(settings)
        self.cleaner = HtmlCleaner()
        self.chunker = SemanticChunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        self.embedder = LocalEmbeddingProvider(settings.groq_embedding_model)
        self.vector_store = build_vector_store(settings)
        self.llm_client = GroqClient(settings)
        self.ingestion_service = IngestionService(
            crawler=self.crawler,
            cleaner=self.cleaner,
            chunker=self.chunker,
            embedder=self.embedder,
            vector_store=self.vector_store,
            raw_store=self.raw_store,
            metadata_store=self.metadata_store,
            default_namespace=settings.default_namespace,
        )
        self.rag_pipeline = RagPipeline(
            embedder=self.embedder,
            vector_store=self.vector_store,
            llm_client=self.llm_client,
            default_namespace=settings.default_namespace,
        )
        self.stats_service = StatsService(
            metadata_store=self.metadata_store,
            vector_store=self.vector_store,
            settings=settings,
        )
