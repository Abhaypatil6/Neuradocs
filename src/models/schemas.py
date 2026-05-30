from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, field_validator


class HealthResponse(BaseModel):
    status: str = "healthy"


class SourceReference(BaseModel):
    url: str
    title: str | None = None
    chunk_id: str
    source: str
    timestamp: str
    score: float | None = None
    excerpt: str | None = None


class IngestRequest(BaseModel):
    urls: list[HttpUrl] = Field(min_length=1)
    namespace: str | None = None


class IngestedDocument(BaseModel):
    url: str
    title: str
    chunks_indexed: int
    namespace: str
    ingested_at: datetime


class IngestResponse(BaseModel):
    indexed_documents: int
    indexed_chunks: int
    namespace: str
    documents: list[IngestedDocument]


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=10)
    namespace: str | None = None

    @field_validator("question")
    @classmethod
    def strip_question(cls, value: str) -> str:
        return value.strip()


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceReference]
    namespace: str


class StatsResponse(BaseModel):
    documents: int
    chunks: int
    vectors: int
    namespaces: list[str]


class MonitorResponse(BaseModel):
    app_name: str
    environment: str
    llm_provider: str
    vector_backend: str
    request_id_header: str


class DocumentChunk(BaseModel):
    chunk_id: str
    text: str
    url: str
    title: str
    namespace: str
    source: str
    timestamp: str
    chunk_index: int


class RetrievedChunk(BaseModel):
    chunk_id: str
    text: str
    metadata: dict
    score: float
