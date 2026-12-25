
"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, Path, status

from app.core.dependencies import (
    get_current_user,
    get_utilisateur_service,
    require_roles,
)
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.schemas import (
    DriverAccountCreate,
    DriverAccountResponse,
    LoginRequest,
    SenderRegisterRequest,
    TokenResponse,
    UserActiveUpdate,
    UtilisateurResponse,
)
from app.modules.utilisateurs.service import UtilisateurService
from app.utils.enums.user_role import UserRole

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


@router.post(
    "/drivers",
    response_model=DriverAccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_driver_account(
    user_data: DriverAccountCreate,
    service: UtilisateurService = Depends(get_utilisateur_service),
    _manager: Utilisateur = Depends(require_roles(UserRole.MANAGER)),
) -> DriverAccountResponse:
    return service.create_driver_account(user_data)


@router.patch(
    "/drivers/{driver_id}/active",
    response_model=DriverAccountResponse,
)
def update_driver_account_status(
    update_data: UserActiveUpdate,
    driver_id: int = Path(gt=0),
    service: UtilisateurService = Depends(get_utilisateur_service),
    _manager: Utilisateur = Depends(require_roles(UserRole.MANAGER)),
) -> DriverAccountResponse:
    return service.update_driver_account_status(driver_id, update_data)