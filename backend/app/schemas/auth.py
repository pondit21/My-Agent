from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    """Schema for new user registration."""

    full_name: str = Field(..., min_length=2, max_length=120, examples=["Tanvir Ahmed"])
    email: EmailStr = Field(..., examples=["tanvir@example.com"])
    password: str = Field(..., min_length=8, max_length=128, examples=["StrongPass123!"])


class UserResponse(BaseModel):
    """Public user profile returned by the API (never includes hashed_password)."""

    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool


class TokenResponse(BaseModel):
    """JWT access and refresh token pair."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Request body for refreshing an expired access token."""

    refresh_token: str
