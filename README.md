# NeuraDocs

NeuraDocs is a production-oriented Retrieval-Augmented Generation application for ingesting documentation URLs and answering questions through a REST API and a browser chat interface.

The original target stack requested Gemini and Pinecone. This implementation keeps the architecture modular and Pinecone-ready, while defaulting to a free-path setup that works with the Groq API key you already have and local embeddings/vector storage. If Pinecone credentials are added later, the vector backend can be switched through environment configuration.

## Features

- FastAPI backend with layered service architecture
- Documentation crawling, HTML cleaning, chunking, embedding, and indexing
- Retrieval pipeline with grounded answer generation
- Modern chat-style frontend with citations
- Stats, health, and monitoring endpoints
- Rate limiting, input validation, structured logging, and request tracing
- Dockerized local deployment and AWS-ready configuration
- Unit, API, and integration test coverage starter suite

## Architecture

```text
src/
├── api/
│   ├── dependencies/
│   ├── middleware/
│   └── routes/
├── core/
│   ├── embeddings/
│   ├── ingestion/
│   ├── llm/
│   ├── rag/
│   └── vectorstore/
├── models/
├── services/
├── static/
├── templates/
└── main.py
```

## Request Flow

### Ingestion

`URL -> Crawl -> Clean -> Chunk -> Embed -> Vector Store`

### Query

`Question -> Embed -> Similarity Search -> Prompt Assembly -> Groq LLM -> Grounded Answer`

## Quick Start

1. Create a virtual environment
2. Install dependencies
3. Copy `.env.example` to `.env`
4. Add `GROQ_API_KEY`
5. Run the app

```bash
pip install -r requirements.txt
uvicorn src.main:app --reload
```

Open:

- App: [http://localhost:8000](http://localhost:8000)
- Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)

## Configuration

Important environment variables:

- `GROQ_API_KEY`
- `GROQ_MODEL`
- `VECTOR_BACKEND=local|pinecone`
- `PINECONE_API_KEY`
- `PINECONE_INDEX_NAME`
- `DEFAULT_NAMESPACE`
- `REQUESTS_PER_MINUTE`

## API Examples

### Ingest

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"urls":["https://fastapi.tiangolo.com/","https://docs.python.org/3/"]}'
```

### Query

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is dependency injection?","top_k":5}'
```

## Production Notes

- Use `VECTOR_BACKEND=pinecone` with Pinecone credentials in cloud deployments
- Store secrets in AWS Secrets Manager or SSM
- Put the app behind Nginx, ALB, or API Gateway
- Move raw document storage to S3 for multi-instance deployments
- Add CI with tests, linting, and image scanning

## Testing

```bash
pytest
```

Additional guides:

- [API documentation](/docs/API.md)
- [Deployment guide](/docs/DEPLOYMENT.md)
- [Testing guide](/docs/TESTING.md)
