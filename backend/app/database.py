from collections.abc import Generator
from sqlalchemy import text
from sqlmodel import Session, create_engine

from app.config import get_settings

settings = get_settings()

# Create the PostgreSQL database engine with connection pool health checks
engine = create_engine(
    settings.sync_database_url,
    echo=settings.DEBUG,
    pool_pre_ping=True,
)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a database session and closes it after the request."""
    with Session(engine) as session:
        yield session


def check_db_connection() -> bool:
    """Verify PostgreSQL connectivity by executing a lightweight SELECT 1 query."""
    try:
        with Session(engine) as session:
            session.exec(text("SELECT 1"))  # type: ignore[call-overload]
        return True
    except Exception:
        return False
