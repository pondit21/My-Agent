from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlmodel import Session, select

from app.core.dependencies import require_admin
from app.database import get_session
from app.models.chat import ChatHistory
from app.models.document import Document
from app.models.job import SavedJob
from app.models.learning import QuizScore
from app.models.user import User
from app.schemas.auth import UserResponse

router = APIRouter(
    prefix="/admin",
    tags=["Admin Dashboard"],
    dependencies=[Depends(require_admin)],
)


@router.get("/stats")
def get_system_stats(session: Session = Depends(get_session)) -> dict[str, int]:
    """Return high-level platform statistics for the Admin Dashboard."""
    return {
        "total_users": session.exec(select(func.count(User.id))).one(),  # type: ignore[arg-type]
        "total_chat_messages": session.exec(select(func.count(ChatHistory.id))).one(),  # type: ignore[arg-type]
        "total_documents": session.exec(select(func.count(Document.id))).one(),  # type: ignore[arg-type]
        "total_saved_jobs": session.exec(select(func.count(SavedJob.id))).one(),  # type: ignore[arg-type]
        "total_quiz_attempts": session.exec(select(func.count(QuizScore.id))).one(),  # type: ignore[arg-type]
    }


@router.get("/users", response_model=list[UserResponse])
def list_all_users(session: Session = Depends(get_session)) -> list[UserResponse]:
    """List all registered users (admin only)."""
    users = session.exec(select(User).order_by(User.created_at.desc())).all()  # type: ignore[union-attr]
    return [
        UserResponse(
            id=u.id,  # type: ignore[arg-type]
            full_name=u.full_name,
            email=u.email,
            role=u.role,
            is_active=u.is_active,
        )
        for u in users
    ]


@router.patch("/users/{user_id}/toggle-active", response_model=UserResponse)
def toggle_user_active_status(
    user_id: int,
    session: Session = Depends(get_session),
) -> UserResponse:
    """Activate or deactivate a user account (admin only)."""
    user = session.exec(select(User).where(User.id == user_id)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.is_active = not user.is_active
    session.add(user)
    session.commit()
    session.refresh(user)

    return UserResponse(
        id=user.id,  # type: ignore[arg-type]
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
    )
