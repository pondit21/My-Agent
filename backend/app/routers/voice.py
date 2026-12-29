import base64
import io
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse

from app.agents.base import AgentContext
from app.agents.voice_agent import VoiceAssistantAgent
from app.config import Settings, get_settings
from app.schemas.voice import TTSRequest, VoiceAskResponse
from app.services.llm_service import LLMService
from app.services.voice_service import synthesize_speech, transcribe_audio

router = APIRouter(prefix="/voice", tags=["Voice Assistant"])


def _detect_language(text: str) -> str:
    """Detect Bangla Unicode characters in transcribed text."""
    return "bn" if any("\u0980" <= ch <= "\u09ff" for ch in text) else "en"


@router.post("/tts")
def text_to_speech(payload: TTSRequest) -> StreamingResponse:
    """Convert Bangla or English text into an MP3 audio stream."""
    try:
        audio_bytes = synthesize_speech(payload.text, payload.language)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Text-to-Speech failed: {exc}",
        ) from exc

    return StreamingResponse(
        io.BytesIO(audio_bytes),
        media_type="audio/mpeg",
        headers={"Content-Disposition": 'inline; filename="pondit_reply.mp3"'},
    )


@router.post("/ask", response_model=VoiceAskResponse)
def voice_ask(
    audio: UploadFile = File(...),
    provider: str = Form(default="auto"),
    settings: Settings = Depends(get_settings),
) -> VoiceAskResponse:
    """
    Full Voice Assistant workflow:
    Audio -> Speech-to-Text -> Language Detection -> VoiceAssistantAgent -> Text-to-Speech.
    """
    audio_bytes = audio.file.read()
    if not audio_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded audio file is empty.")

    try:
        transcribed = transcribe_audio(
            audio_bytes=audio_bytes,
            filename=audio.filename or "audio.webm",
            openai_api_key=settings.OPENAI_API_KEY,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"STT failed: {exc}") from exc

    if not transcribed:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Could not transcribe speech.")

    lang = _detect_language(transcribed)
    agent = VoiceAssistantAgent()
    llm_service = LLMService(settings)

    try:
        result = agent.run(
            AgentContext(message=transcribed, language=lang, provider=provider, is_voice=True),
            llm_service,
        )
        audio_mp3 = synthesize_speech(result.reply, lang)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    return VoiceAskResponse(
        transcribed_text=transcribed,
        detected_language=lang,  # type: ignore[arg-type]
        reply=result.reply,
        audio_base64=base64.b64encode(audio_mp3).decode("ascii"),
        agent_used=result.agent_name,
        provider_used=result.provider_used,
        model_used=result.model_used,
    )
