from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.core.pagination import PaginationParams
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataires.service import DestinataireService
from app.utils.enums.user_role import UserRole

router = APIRouter(
    prefix="/destinataires",
    tags=["Destinataires"],
    dependencies=[Depends(require_roles(UserRole.MANAGER))],
)


def get_destinataire_service(
    db: Session = Depends(get_db),
) -> DestinataireService:
    return DestinataireService(DestinataireRepository(db))


@router.post(
    "",
    response_model=DestinataireResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destinataire(
    destinataire_data: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.create_destinataire(destinataire_data)


@router.get("", response_model=list[DestinataireResponse])
def get_destinataires(
    pagination: PaginationParams = Depends(),
    sort_by: str = "id",
    service: DestinataireService = Depends(get_destinataire_service),
) -> list[DestinataireResponse]:
    return service.get_all_destinataires(pagination, sort_by)


@router.get("/{destinataire_id}", response_model=DestinataireResponse)
def get_destinataire(
    destinataire_id: int = Path(gt=0),
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.get_destinataire(destinataire_id)


@router.patch("/{destinataire_id}", response_model=DestinataireResponse)
def update_destinataire(
    destinataire_data: DestinataireUpdate,
    destinataire_id: int = Path(gt=0),
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.update_destinataire(destinataire_id, destinataire_data)


@router.delete("/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destinataire(
    destinataire_id: int = Path(gt=0),
    service: DestinataireService = Depends(get_destinataire_service),
) -> None:
    service.delete_destinataire(destinataire_id)