from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api.middleware.request_context import RequestContextMiddleware
from src.api.routes import admin, health, ingest, query, web


class FakeIngestionService:
    async def ingest(self, urls, namespace=None):
        return {
            "indexed_documents": len(urls),
            "indexed_chunks": 3,
            "namespace": namespace or "default",
            "documents": [
                {
                    "url": urls[0],
                    "title": "Test Docs",
                    "chunks_indexed": 3,
                    "namespace": namespace or "default",
                    "ingested_at": "2026-05-29T00:00:00+00:00",
                }
            ],
        }


class FakeRagPipeline:
    async def answer(self, question, top_k, namespace=None):
        return {
            "answer": f"Answer for: {question}",
            "sources": [
                {
                    "url": "https://example.com",
                    "title": "Example",
                    "chunk_id": "chunk-1",
                    "source": "memory",
                    "timestamp": "2026-05-29T00:00:00+00:00",
                    "score": 0.99,
                    "excerpt": "Example excerpt",
                }
            ],
            "namespace": namespace or "default",
        }


class FakeStatsService:
    async def get_stats(self):
        return {
            "documents": 1,
            "chunks": 3,
            "vectors": 3,
            "namespaces": ["default"],
        }

    def monitoring_snapshot(self):
        return {
            "app_name": "NeuraDocs",
            "environment": "test",
            "llm_provider": "groq",
            "vector_backend": "local",
            "request_id_header": "X-Request-ID",
        }


class FakeSettings:
    max_urls_per_request = 10
    top_k_max = 10


class FakeContainer:
    settings = FakeSettings()
    ingestion_service = FakeIngestionService()
    rag_pipeline = FakeRagPipeline()
    stats_service = FakeStatsService()


@pytest.fixture
def test_app() -> FastAPI:
    app = FastAPI()
    app.state.container = FakeContainer()
    app.add_middleware(RequestContextMiddleware)
    app.include_router(health.router)
    app.include_router(admin.router)
    app.include_router(ingest.router)
    app.include_router(query.router)
    app.include_router(web.router)
    return app


@pytest.fixture
def client(test_app: FastAPI) -> AsyncIterator[TestClient]:
    with TestClient(test_app) as test_client:
        yield test_client
