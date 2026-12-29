from typing import Literal
from pydantic import BaseModel, Field


class TTSRequest(BaseModel):
    """Request body for converting text into speech (MP3)."""

    text: str = Field(..., min_length=1, max_length=3000)
    language: Literal["bn", "en"] = "bn"


class VoiceAskResponse(BaseModel):
    """Full voice assistant response containing transcription, reply, and base64 MP3 audio."""

    transcribed_text: str
    detected_language: Literal["bn", "en"]
    reply: str
    audio_base64: str
    agent_used: str
    provider_used: str
    model_used: str
