"""Health check API endpoints."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str
    version: str
    environment: str
    service: str


class DetailedHealthResponse(HealthResponse):
    """Detailed health check response model."""

    database: str = "not_configured"
    embedding_model: str
    cors_origins: list[str]


@router.get(
    "",
    response_model=HealthResponse,
    summary="Basic health check",
    description="Returns basic service health status",
)
async def health_check() -> HealthResponse:
    """Basic health check endpoint."""
    return HealthResponse(
        status="healthy",
        version=settings.API_VERSION,
        environment=settings.APP_ENV,
        service=settings.API_TITLE,
    )


@router.get(
    "/detailed",
    response_model=DetailedHealthResponse,
    summary="Detailed health check",
    description="Returns detailed service health including dependencies",
)
async def detailed_health_check() -> DetailedHealthResponse:
    """Detailed health check endpoint with dependency status."""
    return DetailedHealthResponse(
        status="healthy",
        version=settings.API_VERSION,
        environment=settings.APP_ENV,
        service=settings.API_TITLE,
        database="not_configured",  # Will be updated when DB is connected
        embedding_model=settings.EMBEDDING_MODEL,
        cors_origins=settings.cors_origins,
    )