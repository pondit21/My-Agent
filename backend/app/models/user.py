from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.chat import ChatHistory, SavedQuestion
    from app.models.document import Document
    from app.models.job import SavedJob
    from app.models.learning import LearningProgress, QuizScore


def utc_now() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    """Registered user account table."""

    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    full_name: str = Field(max_length=120)
    email: str = Field(max_length=255, unique=True, index=True)
    hashed_password: str = Field(max_length=255)
    role: str = Field(default="user", max_length=20)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    # Relationships
    preferences: Optional["UserPreference"] = Relationship(back_populates="user")
    refresh_tokens: list["RefreshToken"] = Relationship(back_populates="user")
    chat_history: list["ChatHistory"] = Relationship(back_populates="user")
    saved_questions: list["SavedQuestion"] = Relationship(back_populates="user")
    saved_jobs: list["SavedJob"] = Relationship(back_populates="user")
    documents: list["Document"] = Relationship(back_populates="user")
    quiz_scores: list["QuizScore"] = Relationship(back_populates="user")
    learning_progress: list["LearningProgress"] = Relationship(back_populates="user")


class UserPreference(SQLModel, table=True):
    """User-specific AI and UI preferences."""

    __tablename__ = "user_preferences"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True, index=True)
    preferred_language: str = Field(default="bn", max_length=10)
    preferred_llm: str = Field(default="openai", max_length=30)
    voice_enabled: bool = Field(default=True)
    education_level: Optional[str] = Field(default=None, max_length=50)
    updated_at: datetime = Field(default_factory=utc_now)

    user: Optional[User] = Relationship(back_populates="preferences")


class RefreshToken(SQLModel, table=True):
    """JWT refresh tokens for session management and revocation."""

    __tablename__ = "refresh_tokens"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    token: str = Field(max_length=512, unique=True, index=True)
    expires_at: datetime
    is_revoked: bool = Field(default=False)
    created_at: datetime = Field(default_factory=utc_now)

    user: Optional[User] = Relationship(back_populates="refresh_tokens")
