from src.core.config import Settings
from src.core.vectorstore.base import VectorStore
from src.core.vectorstore.local_store import LocalVectorStore
from src.core.vectorstore.pinecone_store import PineconeVectorStore


def build_vector_store(settings: Settings) -> VectorStore:
    if settings.using_pinecone:
        return PineconeVectorStore(settings)
    return LocalVectorStore(settings.metadata_storage_path)
