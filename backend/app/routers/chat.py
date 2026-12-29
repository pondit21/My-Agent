import json
from collections.abc import Iterator
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select

from app.agents.agent_router import AgentRouter
from app.agents.base import AgentContext
from app.config import Settings, get_settings
from app.core.dependencies import get_current_active_user
from app.database import get_session
from app.models.chat import ChatHistory
from app.models.user import User
from app.schemas.chat import ChatHistoryItem, ChatRequest, ChatResponse
from app.services.llm_service import LLMService
from app.services.memory_service import get_recent_history, save_conversation_turn
from app.services.rag_service import retrieve_relevant_context

router = APIRouter(prefix="/chat", tags=["Chat"])


def _detect_language(text: str, requested_language: str) -> str:
    """Detect Bangla Unicode characters when language is 'auto'."""
    if requested_language in ("bn", "en"):
        return requested_language
    has_bangla = any("\u0980" <= ch <= "\u09ff" for ch in text)
    return "bn" if has_bangla else "en"


@router.get("/languages")
def get_supported_languages() -> dict[str, list[str]]:
    """Return the languages supported by Pondit AI."""
    return {"supported_languages": ["Bangla (bn)", "English (en)"]}


@router.get("/providers")
def get_llm_providers(settings: Settings = Depends(get_settings)) -> dict[str, object]:
    """Return configured LLM providers and the current default provider."""
    service = LLMService(settings)
    return {
        "default_provider": settings.DEFAULT_LLM_PROVIDER,
        "configured_providers": service.get_available_providers(),
    }


@router.get("/agents")
def list_available_agents(settings: Settings = Depends(get_settings)) -> dict[str, list[dict[str, str]]]:
    """List all specialized AI agents registered in the central AgentRouter."""
    agent_router = AgentRouter(LLMService(settings))
    return {"agents": agent_router.list_agents()}


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK)
def send_chat_message(
    payload: ChatRequest,
    settings: Settings = Depends(get_settings),
) -> ChatResponse:
    """Stateless chat endpoint routed through AgentRouter."""
    cleaned_message = payload.message.strip()
    if not cleaned_message:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty or whitespace only.",
        )

    lang = _detect_language(cleaned_message, payload.language)
    agent_router = AgentRouter(LLMService(settings))
    context = AgentContext(
        message=cleaned_message,
        language=lang,
        provider=payload.provider,
    )

    try:
        result = agent_router.route(context)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"LLM request failed: {exc}") from exc

    return ChatResponse(
        reply=result.reply,
        detected_language=lang,  # type: ignore[arg-type]
        agent_used=result.agent_name,
        intent=result.intent,
        provider_used=result.provider_used,
        model_used=result.model_used,
    )


@router.post("/stream")
def stream_chat_message(
    payload: ChatRequest,
    settings: Settings = Depends(get_settings),
) -> StreamingResponse:
    """Stream the AI agent response as Server-Sent Events (SSE)."""
    cleaned_message = payload.message.strip()
    if not cleaned_message:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty or whitespace only.",
        )

    lang = _detect_language(cleaned_message, payload.language)
    agent_router = AgentRouter(LLMService(settings))
    context = AgentContext(message=cleaned_message, language=lang, provider=payload.provider)

    try:
        result = agent_router.route(context)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"LLM request failed: {exc}") from exc

    def event_generator() -> Iterator[str]:
        words = result.reply.split(" ")
        for i, word in enumerate(words):
            piece = word if i == 0 else f" {word}"
            yield f"data: {json.dumps({'chunk': piece}, ensure_ascii=False)}\n\n"
        meta = {
            "done": True,
            "agent_used": result.agent_name,
            "intent": result.intent,
            "provider_used": result.provider_used,
            "model_used": result.model_used,
        }
        yield f"data: {json.dumps(meta)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/with-memory", response_model=ChatResponse, status_code=status.HTTP_200_OK)
def send_chat_with_memory(
    payload: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> ChatResponse:
    """Authenticated chat endpoint with PostgreSQL conversation memory and optional RAG."""
    cleaned_message = payload.message.strip()
    if not cleaned_message:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty or whitespace only.",
        )

    lang = _detect_language(cleaned_message, payload.language)
    history = get_recent_history(session, current_user.id, payload.session_id, limit=10)  # type: ignore[arg-type]
    rag_context = (
        retrieve_relevant_context(session, current_user.id, cleaned_message)  # type: ignore[arg-type]
        if payload.use_rag
        else None
    )

    agent_router = AgentRouter(LLMService(settings))
    context = AgentContext(
        message=cleaned_message,
        language=lang,
        provider=payload.provider,
        history=history,
        document_text=rag_context,
    )

    try:
        result = agent_router.route(context)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"LLM request failed: {exc}") from exc

    save_conversation_turn(
        session=session,
        user_id=current_user.id,  # type: ignore[arg-type]
        session_id=payload.session_id,
        user_message=cleaned_message,
        assistant_reply=result.reply,
        agent_name=result.agent_name,
        language=lang,
    )

    return ChatResponse(
        reply=result.reply,
        detected_language=lang,  # type: ignore[arg-type]
        agent_used=result.agent_name,
        intent=result.intent,
        provider_used=result.provider_used,
        model_used=result.model_used,
    )


@router.get("/history/{session_id}", response_model=list[ChatHistoryItem])
def get_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> list[ChatHistoryItem]:
    """Return stored conversation messages for a specific session."""
    records = session.exec(
        select(ChatHistory)
        .where(ChatHistory.user_id == current_user.id, ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.asc())  # type: ignore[union-attr]
    ).all()
    return [
        ChatHistoryItem(
            id=r.id,  # type: ignore[arg-type]
            session_id=r.session_id,
            role=r.role,
            message=r.message,
            agent_name=r.agent_name,
            language=r.language,
            created_at=r.created_at,
        )
        for r in records
    ]
