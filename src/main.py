from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from src.api.middleware.request_context import RequestContextMiddleware
from src.api.routes import admin, health, ingest, query, web
from src.core.config import get_settings
from src.services.container import ServiceContainer
from src.utils.logging import configure_logging

settings = get_settings()
configure_logging(settings.log_level)
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.requests_per_minute}/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.container = ServiceContainer(settings)
    yield


app = FastAPI(
    title="NeuraDocs",
    description="Production-ready documentation assistant with retrieval-augmented generation.",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory="src/static"), name="static")

app.include_router(health.router)
app.include_router(admin.router)
app.include_router(ingest.router)
app.include_router(query.router)
app.include_router(web.router)
