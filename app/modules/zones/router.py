from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.core.pagination import PaginationParams
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zones.service import ZoneService
from app.utils.enums.user_role import UserRole

router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
    dependencies=[Depends(require_roles(UserRole.MANAGER))],
)


def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(ZoneRepository(db))


@router.post("", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(
    zone_data: ZoneCreate,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.create_zone(zone_data)


@router.get("", response_model=list[ZoneResponse])
def get_zones(
    pagination: PaginationParams = Depends(),
    sort_by: str = "id",
    service: ZoneService = Depends(get_zone_service),
) -> list[ZoneResponse]:
    return service.get_all_zones(pagination, sort_by)


@router.get("/code-postal/{code_postal}", response_model=ZoneResponse)
def get_zone_by_code_postal(
    code_postal: str,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.get_zone_by_code_postal(code_postal)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: int = Path(gt=0),
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.get_zone(zone_id)


@router.patch("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_data: ZoneUpdate,
    zone_id: int = Path(gt=0),
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.update_zone(zone_id, zone_data)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(
    zone_id: int = Path(gt=0),
    service: ZoneService = Depends(get_zone_service),
) -> None:
    service.delete_zone(zone_id)