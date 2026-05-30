# API Documentation

## Endpoints

### `GET /health`

Returns:

```json
{
  "status": "healthy"
}
```

### `GET /stats`

Returns index metadata and vector counts:

```json
{
  "documents": 12,
  "chunks": 248,
  "vectors": 248,
  "namespaces": ["default"]
}
```

### `GET /monitoring`

Returns runtime configuration details suitable for light monitoring hooks.

### `POST /ingest`

Request:

```json
{
  "urls": [
    "https://fastapi.tiangolo.com/",
    "https://docs.python.org/3/"
  ],
  "namespace": "engineering"
}
```

Response:

```json
{
  "indexed_documents": 2,
  "indexed_chunks": 122,
  "namespace": "engineering",
  "documents": []
}
```

### `POST /query`

Request:

```json
{
  "question": "What is dependency injection?",
  "top_k": 5,
  "namespace": "engineering"
}
```

Response:

```json
{
  "answer": "Dependency injection in FastAPI lets dependencies be declared in function parameters...",
  "sources": [],
  "namespace": "engineering"
}
```

## OpenAPI

Interactive API docs are available at:

- `/docs`
- `/redoc`
