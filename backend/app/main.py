from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.core.rate_limit import RateLimitMiddleware
from app.routers import admin, auth, chat, coding, documents, health, jobs, voice

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    description="Multimodal Personal AI Agent Backend (Bangladesh Govt Jobs, Coding, Voice, Document Reader)",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

# Apply rate limiting middleware (60 requests/minute per IP)
app.add_middleware(RateLimitMiddleware, max_requests=60, window_seconds=60)

# Configure CORS so the React frontend can communicate with this API safely
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch unhandled server exceptions and return a clean JSON error response."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected internal server error occurred.",
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
        },
    )


# Register modular routers
app.include_router(health.router)
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(chat.router, prefix=settings.API_V1_PREFIX)
app.include_router(jobs.router, prefix=settings.API_V1_PREFIX)
app.include_router(coding.router, prefix=settings.API_V1_PREFIX)
app.include_router(documents.router, prefix=settings.API_V1_PREFIX)
app.include_router(voice.router, prefix=settings.API_V1_PREFIX)
app.include_router(admin.router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Root"])
def read_root() -> dict[str, str]:
    """Root endpoint to verify the API server is running."""
    return {
        "message": f"Welcome to {settings.APP_NAME}! Your Multimodal Personal AI Agent is ready.",
        "docs_url": "/docs",
    }
