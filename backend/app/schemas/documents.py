from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class DocumentResponse(BaseModel):
    """Metadata and summary of an uploaded document."""

    id: int
    filename: str
    file_type: str
    extracted_preview: str
    summary: Optional[str] = None
    created_at: datetime


class DocumentQuestionRequest(BaseModel):
    """Ask a question about a specific uploaded document."""

    question: str = Field(..., min_length=2, max_length=2000)
    language: Literal["bn", "en"] = "bn"
    provider: Literal["openai", "gemini", "auto"] = "auto"


class DocumentQuestionResponse(BaseModel):
    """Answer generated from the uploaded document's extracted text."""

    document_id: int
    filename: str
    answer: str
    agent_used: str
    provider_used: str
    model_used: str
