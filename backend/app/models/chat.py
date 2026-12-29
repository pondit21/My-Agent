from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.user import User


def utc_now() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


class ChatHistory(SQLModel, table=True):
    """Stores conversation messages between users and AI agents."""

    __tablename__ = "chat_history"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    session_id: str = Field(max_length=100, index=True)
    role: str = Field(max_length=20)  # 'user' or 'assistant'
    message: str
    agent_name: Optional[str] = Field(default=None, max_length=60)
    language: str = Field(default="bn", max_length=10)
    created_at: datetime = Field(default_factory=utc_now)

    user: Optional["User"] = Relationship(back_populates="chat_history")


class SavedQuestion(SQLModel, table=True):
    """Stores bookmarked questions and answers for quick revision."""

    __tablename__ = "saved_questions"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    category: str = Field(default="general", max_length=50)
    question: str
    answer: str
    created_at: datetime = Field(default_factory=utc_now)

    user: Optional["User"] = Relationship(back_populates="saved_questions")
