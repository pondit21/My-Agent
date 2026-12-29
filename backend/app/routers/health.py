from fastapi import APIRouter, Depends

from app.config import Settings, get_settings
from app.database import check_db_connection
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Health check endpoint returning service status and environment info."""
    return HealthResponse(
        status="healthy",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )


@router.get("/health/db")
def database_health_check() -> dict[str, str]:
    """Verify PostgreSQL database connectivity."""
    is_connected = check_db_connection()
    return {
        "database": "connected" if is_connected else "disconnected",
    }
