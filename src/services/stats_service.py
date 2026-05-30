from src.models.schemas import MonitorResponse, StatsResponse


class StatsService:
    def __init__(self, metadata_store, vector_store, settings) -> None:
        self.metadata_store = metadata_store
        self.vector_store = vector_store
        self.settings = settings

    async def get_stats(self) -> StatsResponse:
        metadata_stats = self.metadata_store.stats()
        vector_count = await self.vector_store.vector_count()
        return StatsResponse(
            documents=metadata_stats["documents"],
            chunks=metadata_stats["chunks"],
            vectors=vector_count,
            namespaces=metadata_stats["namespaces"],
        )

    def monitoring_snapshot(self) -> MonitorResponse:
        return MonitorResponse(
            app_name=self.settings.app_name,
            environment=self.settings.app_env,
            llm_provider=self.settings.llm_provider,
            vector_backend=self.settings.vector_backend,
            request_id_header="X-Request-ID",
        )
