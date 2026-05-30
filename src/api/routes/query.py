from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies.container import get_container
from src.models.schemas import QueryRequest, QueryResponse

router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query_documents(payload: QueryRequest, container=Depends(get_container)) -> QueryResponse:
    if payload.top_k > container.settings.top_k_max:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"top_k must be less than or equal to {container.settings.top_k_max}",
        )
    return await container.rag_pipeline.answer(
        question=payload.question,
        top_k=payload.top_k,
        namespace=payload.namespace,
    )
