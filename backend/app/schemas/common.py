from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Schema for the health check endpoint response."""

    status: str
    service: str
    version: str
    environment: str


class ErrorResponse(BaseModel):
    """Standardized error response schema."""

    detail: str
    status_code: int
