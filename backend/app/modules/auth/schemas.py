"""Explicit authentication request and response DTOs."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.user import UserRole


class RegisterRequest(BaseModel):
    """Passenger self-registration request; role is never client-supplied."""

    model_config = ConfigDict(extra="forbid")

    email: str
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=255)


class LoginRequest(BaseModel):
    """Login request accepting loose strings to preserve generic failures."""

    model_config = ConfigDict(extra="forbid")

    email: str
    password: str = Field(max_length=1024)


class UserPublic(BaseModel):
    """Public user representation with no credential fields."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    display_name: str
    role: UserRole
    is_active: bool


class TokenResponse(BaseModel):
    """Access-token response; refresh tokens are delivered via HttpOnly cookie."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: UserPublic
