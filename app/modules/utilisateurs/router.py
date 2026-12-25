
"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_utilisateur_service
from app.modules.utilisateurs.schemas import (
    SenderRegisterRequest,
    UtilisateurResponse,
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
