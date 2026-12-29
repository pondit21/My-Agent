from sqlmodel import Session, select

from app.models.chat import ChatHistory


def get_recent_history(
    session: Session,
    user_id: int,
    session_id: str,
    limit: int = 10,
) -> list[dict[str, str]]:
    """Fetch the most recent conversation turns for a user session in chronological order."""
    records = session.exec(
        select(ChatHistory)
        .where(ChatHistory.user_id == user_id, ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.desc())  # type: ignore[union-attr]
        .limit(limit)
    ).all()
    records_chrono = list(reversed(records))
    return [{"role": r.role, "content": r.message} for r in records_chrono]


def save_conversation_turn(
    session: Session,
    user_id: int,
    session_id: str,
    user_message: str,
    assistant_reply: str,
    agent_name: str,
    language: str,
) -> None:
    """Persist both the user message and assistant reply to PostgreSQL."""
    session.add(
        ChatHistory(
            user_id=user_id,
            session_id=session_id,
            role="user",
            message=user_message,
            language=language,
        )
    )
    session.add(
        ChatHistory(
            user_id=user_id,
            session_id=session_id,
            role="assistant",
            message=assistant_reply,
            agent_name=agent_name,
            language=language,
        )
    )
    session.commit()
