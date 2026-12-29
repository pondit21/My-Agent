from datetime import date, datetime, timezone
from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.user import User


def utc_now() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


class SavedJob(SQLModel, table=True):
    """Stores verified Bangladesh government job circulars bookmarked by users."""

    __tablename__ = "saved_jobs"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    title: str = Field(max_length=255)
    organization: str = Field(max_length=255)
    grade_range: Optional[str] = Field(default=None, max_length=50)
    education_required: Optional[str] = Field(default=None, max_length=120)
    deadline: Optional[date] = Field(default=None)
    published_date: Optional[date] = Field(default=None)
    source_url: str = Field(max_length=500)
    notes: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=utc_now)

    user: Optional["User"] = Relationship(back_populates="saved_jobs")
