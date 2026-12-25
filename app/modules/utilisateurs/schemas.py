
"""Pydantic schemas for user authentication."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.utils.enums.user_role import UserRole


class SenderRegisterRequest(BaseModel):
    """Data required for sender registration."""

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    telephone: str = Field(min_length=1, max_length=20)
    adresse: str = Field(min_length=1, max_length=255)


class LoginRequest(BaseModel):
    """Credentials required for login."""

    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """JWT access token returned after login."""

    access_token: str
    token_type: str = "bearer"


class UtilisateurResponse(BaseModel):
    """Safe user information returned by the API."""

    id: int
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
