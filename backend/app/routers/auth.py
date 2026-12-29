from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
import jwt
from sqlmodel import Session, select

from app.core.dependencies import get_current_active_user, require_admin
from app.core.jwt import create_access_token, create_refresh_token, decode_token
from app.core.security import hash_password, verify_password
from app.database import get_session
from app.models.user import RefreshToken, User, UserPreference
from app.schemas.auth import (
    RefreshTokenRequest,
    TokenResponse,
    UserRegisterRequest,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    payload: UserRegisterRequest,
    session: Session = Depends(get_session),
) -> UserResponse:
    """Register a new user account and initialize default preferences."""
    existing_user = session.exec(select(User).where(User.email == payload.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    new_user = User(
        full_name=payload.full_name.strip(),
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        role="user",
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    # Create default user preferences
    preferences = UserPreference(user_id=new_user.id)  # type: ignore[arg-type]
    session.add(preferences)
    session.commit()

    return UserResponse(
        id=new_user.id,  # type: ignore[arg-type]
        full_name=new_user.full_name,
        email=new_user.email,
        role=new_user.role,
        is_active=new_user.is_active,
    )


@router.post("/login", response_model=TokenResponse)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
) -> TokenResponse:
    """Authenticate user with email (username field) and password, returning JWT tokens."""
    user = session.exec(select(User).where(User.email == form_data.username.lower())).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled.",
        )

    access_token = create_access_token(subject=str(user.id), role=user.role)
    refresh_token_str, expires_at = create_refresh_token(subject=str(user.id))

    db_refresh_token = RefreshToken(
        user_id=user.id,  # type: ignore[arg-type]
        token=refresh_token_str,
        expires_at=expires_at,
    )
    session.add(db_refresh_token)
    session.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_access_token(
    payload: RefreshTokenRequest,
    session: Session = Depends(get_session),
) -> TokenResponse:
    """Issue a new access token using a valid, non-revoked refresh token."""
    try:
        decoded = decode_token(payload.refresh_token)
        if decoded.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type.")
        user_id = int(decoded["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token.")

    stored_token = session.exec(
        select(RefreshToken).where(RefreshToken.token == payload.refresh_token)
    ).first()

    if not stored_token or stored_token.is_revoked:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token is revoked or unknown.")

    if stored_token.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has expired.")

    user = session.exec(select(User).where(User.id == user_id)).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive.")

    # Revoke old refresh token and issue a fresh pair (token rotation)
    stored_token.is_revoked = True
    new_access = create_access_token(subject=str(user.id), role=user.role)
    new_refresh, new_expires = create_refresh_token(subject=str(user.id))

    session.add(RefreshToken(user_id=user.id, token=new_refresh, expires_at=new_expires))  # type: ignore[arg-type]
    session.commit()

    return TokenResponse(access_token=new_access, refresh_token=new_refresh)


@router.post("/logout")
def logout_user(
    payload: RefreshTokenRequest,
    session: Session = Depends(get_session),
) -> dict[str, str]:
    """Revoke the provided refresh token to log the user out."""
    stored_token = session.exec(
        select(RefreshToken).where(RefreshToken.token == payload.refresh_token)
    ).first()
    if stored_token:
        stored_token.is_revoked = True
        session.commit()
    return {"message": "Successfully logged out."}


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: User = Depends(get_current_active_user)) -> UserResponse:
    """Return the authenticated user's profile."""
    return UserResponse(
        id=current_user.id,  # type: ignore[arg-type]
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
    )


@router.get("/admin-check")
def check_admin_access(admin_user: User = Depends(require_admin)) -> dict[str, str]:
    """Protected endpoint accessible only by users with the 'admin' role."""
    return {"message": f"Admin access granted for {admin_user.email}."}
