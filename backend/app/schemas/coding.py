from typing import Literal, Optional
from pydantic import BaseModel, Field


class CodingTaskRequest(BaseModel):
    """Request schema for coding assistance (explain, generate, debug, review, exercise)."""

    task_type: Literal["explain", "generate", "debug", "review", "structure", "exercise"]
    topic_or_language: str = Field(
        default="Python / FastAPI",
        max_length=100,
        examples=["Python / FastAPI"],
    )
    prompt: str = Field(
        ...,
        min_length=3,
        max_length=6000,
        description="Code snippet, error traceback, or feature description.",
        examples=["Explain how FastAPI Depends() works with a short example."],
    )
    error_message: Optional[str] = Field(
        default=None,
        max_length=3000,
        description="Optional traceback or API error response when task_type is 'debug'.",
    )
    language: Literal["bn", "en"] = "bn"
    provider: Literal["openai", "gemini", "auto"] = "auto"


class CodingTaskResponse(BaseModel):
    """Response schema for coding assistant endpoints."""

    task_type: str
    answer: str
    agent_used: str
    provider_used: str
    model_used: str
