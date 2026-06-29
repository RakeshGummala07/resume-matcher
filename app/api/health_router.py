"""
Health check router.
"""
from fastapi import APIRouter

from app.config import settings
from app.schemas.match_schema import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health() -> HealthResponse:
    """Returns application health status and version."""
    return HealthResponse(status="ok", version=settings.APP_VERSION)
