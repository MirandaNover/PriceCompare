"""FastAPI application entrypoint."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from .config import settings
from .routers import agent, bom, cad, jobs, offers, parts


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """
    Global lifespan handler.

    Reserved for future warm-up hooks (e.g. populating vendor caches). For now
    it simply yields control back to FastAPI.
    """
    yield


def create_app() -> FastAPI:
    """Instantiate the FastAPI application with project-wide configuration."""

    app = FastAPI(
        title="Fort PriceCompare API",
        description="Internal tooling for multi-vendor BOM and CAD quoting workflows.",
        version="0.1.0",
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )

    allowed_origins = settings.cors_allowed_origins.origins or [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )

    app.include_router(parts.router)
    app.include_router(offers.router)
    app.include_router(bom.router)
    app.include_router(jobs.router)
    app.include_router(agent.router)
    app.include_router(cad.router)

    @app.get("/health", tags=["system"])
    async def healthcheck() -> dict[str, str]:
        """Simple health probe for container orchestrators."""

        return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}

    return app


app = create_app()

