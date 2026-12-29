from datetime import date, datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field, HttpUrl


class EligibilityCheckRequest(BaseModel):
    """Input for checking baseline Bangladesh government job eligibility."""

    user_education: Literal["ssc", "hsc", "diploma", "bachelor", "masters"]
    required_education: Literal["ssc", "hsc", "diploma", "bachelor", "masters"]
    age: int = Field(..., ge=14, le=65)
    max_age_limit: int = Field(default=30, ge=25, le=35)


class SavedJobCreate(BaseModel):
    """Schema for bookmarking a verified government job circular."""

    title: str = Field(..., min_length=3, max_length=255, examples=["Office Assistant (Grade 16)"])
    organization: str = Field(..., min_length=2, max_length=255, examples=["Ministry of Public Administration"])
    grade_range: Optional[str] = Field(default=None, max_length=50, examples=["Grade 16-20"])
    education_required: Optional[str] = Field(default=None, max_length=120, examples=["HSC / Diploma"])
    deadline: Optional[date] = None
    published_date: Optional[date] = None
    source_url: HttpUrl = Field(..., examples=["https://alljobs.teletalk.com.bd"])
    notes: Optional[str] = None


class SavedJobResponse(BaseModel):
    """Saved job response including computed deadline status."""

    id: int
    title: str
    organization: str
    grade_range: Optional[str]
    education_required: Optional[str]
    deadline: Optional[date]
    published_date: Optional[date]
    source_url: str
    notes: Optional[str]
    deadline_status: Optional[dict[str, object]] = None
    created_at: datetime


class JobQuizRequest(BaseModel):
    """Request to generate Bangladesh Govt Job preparation MCQs."""

    subject: Literal["Bangla", "English", "Mathematics", "General Knowledge", "ICT"]
    num_questions: int = Field(default=5, ge=1, le=15)
    language: Literal["bn", "en"] = "bn"
    provider: Literal["openai", "gemini", "auto"] = "auto"


class QuizScoreCreate(BaseModel):
    """Save a completed quiz score for progress tracking."""

    subject: Literal["Bangla", "English", "Mathematics", "General Knowledge", "ICT", "Coding"]
    topic: Optional[str] = Field(default=None, max_length=120)
    total_questions: int = Field(..., ge=1, le=100)
    correct_answers: int = Field(..., ge=0, le=100)


class QuizScoreResponse(BaseModel):
    """Saved quiz score record."""

    id: int
    subject: str
    topic: Optional[str]
    total_questions: int
    correct_answers: int
    score_percentage: float
    created_at: datetime
