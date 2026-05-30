from fastapi import APIRouter, Depends

from src.api.dependencies.container import get_container
from src.models.schemas import MonitorResponse, StatsResponse

router = APIRouter(tags=["admin"])


@router.get("/stats", response_model=StatsResponse)
async def get_stats(container=Depends(get_container)) -> StatsResponse:
    return await container.stats_service.get_stats()


@router.get("/monitoring", response_model=MonitorResponse)
async def monitoring(container=Depends(get_container)) -> MonitorResponse:
    return container.stats_service.monitoring_snapshot()
