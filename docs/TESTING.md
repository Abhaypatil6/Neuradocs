# Testing Guide

## Run tests

```bash
pytest
```

## Suggested quality gates

- `pytest --maxfail=1 --disable-warnings`
- `python -m compileall src`
- Add CI for linting and tests before deployment

## Coverage target

The project is structured for 80%+ coverage with additional mocking around:

- Groq client calls
- HTTP ingestion requests
- Pinecone integrations
