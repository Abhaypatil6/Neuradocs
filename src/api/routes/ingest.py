from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies.container import get_container
from src.models.schemas import IngestRequest, IngestResponse

router = APIRouter(tags=["ingestion"])


@router.post("/ingest", response_model=IngestResponse, status_code=status.HTTP_202_ACCEPTED)
async def ingest_documents(payload: IngestRequest, container=Depends(get_container)) -> IngestResponse:
    if len(payload.urls) > container.settings.max_urls_per_request:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Maximum {container.settings.max_urls_per_request} URLs per request.",
        )
    return await container.ingestion_service.ingest(
        urls=[str(url) for url in payload.urls],
        namespace=payload.namespace,
    )
