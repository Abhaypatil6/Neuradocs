from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="NeuraDocs", alias="APP_NAME")
    app_env: Literal["development", "staging", "production"] = Field(
        default="development",
        alias="APP_ENV",
    )
    app_debug: bool = Field(default=False, alias="APP_DEBUG")
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    allowed_origins: list[str] = Field(default_factory=list, alias="ALLOWED_ORIGINS")
    requests_per_minute: int = Field(default=60, alias="REQUESTS_PER_MINUTE")
    raw_storage_path: str = Field(default="./data/raw", alias="RAW_STORAGE_PATH")
    metadata_storage_path: str = Field(
        default="./data/metadata",
        alias="METADATA_STORAGE_PATH",
    )
    vector_backend: Literal["local", "pinecone"] = Field(
        default="local",
        alias="VECTOR_BACKEND",
    )
    embedding_provider: Literal["local"] = Field(
        default="local",
        alias="EMBEDDING_PROVIDER",
    )
    llm_provider: Literal["groq"] = Field(default="groq", alias="LLM_PROVIDER")
    default_namespace: str = Field(default="default", alias="DEFAULT_NAMESPACE")
    top_k_default: int = Field(default=5, alias="TOP_K_DEFAULT")
    top_k_max: int = Field(default=10, alias="TOP_K_MAX")
    chunk_size: int = Field(default=900, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=150, alias="CHUNK_OVERLAP")
    max_urls_per_request: int = Field(default=10, alias="MAX_URLS_PER_REQUEST")
    http_timeout_seconds: int = Field(default=20, alias="HTTP_TIMEOUT_SECONDS")
    http_max_redirects: int = Field(default=5, alias="HTTP_MAX_REDIRECTS")
    user_agent: str = Field(default="NeuraDocs/1.0", alias="USER_AGENT")

    groq_api_key: str | None = Field(default=None, alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.3-70b-versatile", alias="GROQ_MODEL")
    groq_embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        alias="GROQ_EMBEDDING_MODEL",
    )

    pinecone_api_key: str | None = Field(default=None, alias="PINECONE_API_KEY")
    pinecone_index_name: str = Field(
        default="neuradocs",
        alias="PINECONE_INDEX_NAME",
    )
    pinecone_cloud: str = Field(default="aws", alias="PINECONE_CLOUD")
    pinecone_region: str = Field(default="us-east-1", alias="PINECONE_REGION")

    @property
    def using_pinecone(self) -> bool:
        return self.vector_backend == "pinecone" and bool(self.pinecone_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
