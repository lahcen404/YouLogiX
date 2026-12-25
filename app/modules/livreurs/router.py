from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.core.pagination import PaginationParams
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)
from app.modules.livreurs.service import LivreurService
from app.utils.enums.user_role import UserRole

router = APIRouter(
    prefix="/livreurs",
    tags=["Livreurs"],
    dependencies=[Depends(require_roles(UserRole.MANAGER))],
)


def get_livreur_service(db: Session = Depends(get_db)) -> LivreurService:
    return LivreurService(LivreurRepository(db))


@router.post("", response_model=LivreurResponse, status_code=status.HTTP_201_CREATED)
def create_livreur(
    livreur_data: LivreurCreate,
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.create_livreur(livreur_data)


@router.get("", response_model=list[LivreurResponse])
def get_livreurs(
    pagination: PaginationParams = Depends(),
    sort_by: str = "id",
    zone_id: int | None = Query(default=None, gt=0),
    service: LivreurService = Depends(get_livreur_service),
) -> list[LivreurResponse]:
    if zone_id is not None:
        return service.get_livreurs_by_zone(zone_id, pagination)
    return service.get_all_livreurs(pagination, sort_by)


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(
    livreur_id: int = Path(gt=0),
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.get_livreur(livreur_id)


@router.patch("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(
    livreur_data: LivreurUpdate,
    livreur_id: int = Path(gt=0),
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.update_livreur(livreur_id, livreur_data)


@router.delete("/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_livreur(
    livreur_id: int = Path(gt=0),
    service: LivreurService = Depends(get_livreur_service),
) -> None:
    service.delete_livreur(livreur_id)