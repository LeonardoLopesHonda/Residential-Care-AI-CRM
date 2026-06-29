from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logger import setup_logging
from app.db.models import init_db
from app.routers import audit, demos, health, incidents, intake

setup_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Residential Care CRM AI Layer",
        description="AI workflow layer for elderly residential care facilities",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin, "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(intake.router)
    app.include_router(incidents.router)
    app.include_router(demos.router)
    app.include_router(audit.router)

    return app


app = create_app()
