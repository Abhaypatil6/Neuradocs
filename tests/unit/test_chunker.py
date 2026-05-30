from src.core.ingestion.chunker import SemanticChunker


def test_chunker_splits_large_text():
    chunker = SemanticChunker(chunk_size=40, chunk_overlap=10)
    text = (
        "FastAPI provides dependency injection. It also supports data validation. "
        "This makes APIs easier to build."
    )

    chunks = chunker.split(text)

    assert len(chunks) >= 2
    assert all(len(chunk) <= 40 for chunk in chunks)


def test_chunker_ignores_empty_text():
    chunker = SemanticChunker(chunk_size=40, chunk_overlap=10)
    assert chunker.split("   ") == []
