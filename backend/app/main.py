"""FastAPI application entry point.

Wiring order mirrors the spec: initialize FastAPI -> load configuration ->
connect database -> register API routes -> (server started by uvicorn).
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    cover_routes,
    job_routes,
    resume_routes,
    tracker_routes,
)
from app.config import get_settings
from app.database import init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create tables on startup so a fresh checkout runs with zero setup."""
    init_db()
    yield


def create_app() -> FastAPI:
    """Application factory (used by uvicorn and the test suite)."""
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=(
            "Full-stack AI app that analyzes job descriptions, scores ATS match, "
            "generates tailored resumes & cover letters, and tracks applications."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["meta"])
    def health() -> dict[str, str]:
        return {"status": "ok", "app": settings.app_name}

    api_prefix = "/api/v1"
    app.include_router(resume_routes.router, prefix=api_prefix)
    app.include_router(job_routes.router, prefix=api_prefix)
    app.include_router(cover_routes.router, prefix=api_prefix)
    app.include_router(tracker_routes.router, prefix=api_prefix)

    return app


app = create_app()
