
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


class DriverAccountCreate(BaseModel):
    """Data required for a manager to create a driver account."""

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    zone_assignee_id: int | None = Field(default=None, gt=0)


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


class DriverAccountResponse(UtilisateurResponse):
    """Driver account information with its associated driver profile ID."""

    livreur_id: int


class UserActiveUpdate(BaseModel):
    """Data for activating or deactivating a user account."""

    is_active: bool
