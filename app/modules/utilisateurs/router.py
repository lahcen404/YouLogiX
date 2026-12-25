
"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_utilisateur_service, get_current_user
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.schemas import (
    SenderRegisterRequest,
    UtilisateurResponse,
    LoginRequest,
    TokenResponse,
)
from app.modules.utilisateurs.service import UtilisateurService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UtilisateurResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_sender(
    user_data: SenderRegisterRequest,
    service: UtilisateurService = Depends(get_utilisateur_service),
) -> UtilisateurResponse:
    return service.register_sender(user_data)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    credentials: LoginRequest,
    service: UtilisateurService = Depends(get_utilisateur_service),
) -> TokenResponse:
    return service.authenticate_user(credentials)


@router.get(
    "/me",
    response_model=UtilisateurResponse,
)
def get_me(
    current_user: Utilisateur = Depends(get_current_user),
) -> UtilisateurResponse:
    return UtilisateurResponse.model_validate(current_user)