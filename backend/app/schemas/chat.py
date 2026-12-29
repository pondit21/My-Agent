from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Incoming chat request payload from the user."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="The user's question or prompt in Bangla or English.",
        examples=["বাংলাদেশ সরকারি চাকরির প্রস্তুতি কীভাবে শুরু করব?"],
    )
    language: Literal["bn", "en", "auto"] = Field(
        default="auto",
        description="Preferred response language: 'bn' (Bangla), 'en' (English), or 'auto'.",
    )
    provider: Literal["openai", "gemini", "auto"] = Field(
        default="auto",
        description="LLM provider to use: 'openai', 'gemini', or 'auto' (uses DEFAULT_LLM_PROVIDER).",
    )
    session_id: str = Field(
        default="default",
        max_length=100,
        description="Conversation session ID for memory tracking.",
    )
    use_rag: bool = Field(
        default=False,
        description="Whether to retrieve relevant context from the user's uploaded documents.",
    )


class ChatResponse(BaseModel):
    """Structured chat response returned by the API."""

    reply: str
    detected_language: Literal["bn", "en"]
    agent_used: str
    intent: str
    provider_used: str
    model_used: str


class ChatHistoryItem(BaseModel):
    """Single message record from conversation history."""

    id: int
    session_id: str
    role: str
    message: str
    agent_name: Optional[str]
    language: str
    created_at: datetime
