from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.core.pagination import PaginationParams
from app.modules.clients.repository import ClientRepository
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisCreate,
    ColisResponse,
    ColisUpdate,
    PublicColisStatusResponse,
)
from app.modules.colis.service import ColisService
from app.modules.historique.repository import HistoriqueRepository
from app.modules.livreurs.repository import LivreurRepository
from app.modules.utilisateurs.models import Utilisateur
from app.utils.enums import ParcelStatus, Priority
from app.utils.enums.user_role import UserRole

router = APIRouter(prefix="/colis", tags=["Colis"])
public_tracking_router = APIRouter(prefix="/public/colis", tags=["Public Tracking"])


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisService(
        ColisRepository(db),
        HistoriqueRepository(db),
        ClientRepository(db),
        LivreurRepository(db),
    )


@router.post("", response_model=ColisResponse, status_code=status.HTTP_201_CREATED)
def create_colis(
    colis_data: ColisCreate,
    current_user: Utilisateur = Depends(
        require_roles(UserRole.MANAGER, UserRole.SENDER)
    ),
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.create_colis(colis_data, current_user)


@router.get("", response_model=list[ColisResponse])
def get_colis_list(
    pagination: PaginationParams = Depends(),
    sort_by: str = "id",
    status_filter: ParcelStatus | None = Query(default=None, alias="status"),
    zone_id: int | None = Query(default=None, gt=0),
    ville_destination: str | None = None,
    priorite: Priority | None = None,
    livreur_id: int | None = Query(default=None, gt=0),
    current_user: Utilisateur = Depends(
        require_roles(UserRole.MANAGER, UserRole.DRIVER, UserRole.SENDER)
    ),
    service: ColisService = Depends(get_colis_service),
) -> list[ColisResponse]:
    return service.get_all_colis(
        current_user=current_user,
        pagination=pagination,
        sort_by=sort_by,
        status=status_filter,
        zone_id=zone_id,
        ville_destination=ville_destination,
        priorite=priorite,
        livreur_id=livreur_id,
    )


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis(
    colis_id: int = Path(gt=0),
    current_user: Utilisateur = Depends(
        require_roles(UserRole.MANAGER, UserRole.DRIVER, UserRole.SENDER)
    ),
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.get_colis(colis_id, current_user)


@router.patch("/{colis_id}", response_model=ColisResponse)
def update_colis(
    colis_data: ColisUpdate,
    colis_id: int = Path(gt=0),
    current_user: Utilisateur = Depends(
        require_roles(UserRole.MANAGER, UserRole.DRIVER)
    ),
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.update_colis(colis_id, colis_data, current_user)


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(
    colis_id: int = Path(gt=0),
    current_user: Utilisateur = Depends(require_roles(UserRole.MANAGER)),
    service: ColisService = Depends(get_colis_service),
) -> None:
    service.delete_colis(colis_id, current_user)


@public_tracking_router.get(
    "/{colis_id}/statut",
    response_model=PublicColisStatusResponse,
)
def get_public_colis_status(
    colis_id: int = Path(gt=0),
    service: ColisService = Depends(get_colis_service),
) -> PublicColisStatusResponse:
    return service.get_public_tracking(colis_id)