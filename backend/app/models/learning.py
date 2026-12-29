from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.user import User


def utc_now() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


class QuizScore(SQLModel, table=True):
    """Tracks user quiz attempts and scores across subjects."""

    __tablename__ = "quiz_scores"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    subject: str = Field(max_length=80, index=True)
    topic: Optional[str] = Field(default=None, max_length=120)
    total_questions: int
    correct_answers: int
    score_percentage: float
    created_at: datetime = Field(default_factory=utc_now)

    user: Optional["User"] = Relationship(back_populates="quiz_scores")


class LearningProgress(SQLModel, table=True):
    """Tracks user progress in coding and government job preparation topics."""

    __tablename__ = "learning_progress"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    track: str = Field(max_length=80, index=True)  # e.g., 'govt_job' or 'coding'
    topic: str = Field(max_length=150)
    completion_percentage: int = Field(default=0)
    status: str = Field(default="in_progress", max_length=30)
    updated_at: datetime = Field(default_factory=utc_now)

    user: Optional["User"] = Relationship(back_populates="learning_progress")
