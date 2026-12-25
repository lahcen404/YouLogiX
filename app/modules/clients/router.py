from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.core.pagination import PaginationParams
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import ClientService
from app.utils.enums.user_role import UserRole

router = APIRouter(
    prefix="/clients",
    tags=["Clients"],
    dependencies=[Depends(require_roles(UserRole.MANAGER))],
)


def get_client_service(db: Session = Depends(get_db)) -> ClientService:
    return ClientService(ClientRepository(db))


@router.post("", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(
    client_data: ClientCreate,
    service: ClientService = Depends(get_client_service),
) -> ClientResponse:
    return service.create_client(client_data)


@router.get("", response_model=list[ClientResponse])
def get_clients(
    pagination: PaginationParams = Depends(),
    sort_by: str = "id",
    service: ClientService = Depends(get_client_service),
) -> list[ClientResponse]:
    return service.get_all_clients(pagination, sort_by)


@router.get("/by-email/{email}", response_model=ClientResponse)
def get_client_by_email(
    email: str,
    service: ClientService = Depends(get_client_service),
) -> ClientResponse:
    return service.get_client_by_email(email)


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int = Path(gt=0),
    service: ClientService = Depends(get_client_service),
) -> ClientResponse:
    return service.get_client(client_id)


@router.patch("/{client_id}", response_model=ClientResponse)
def update_client(
    client_data: ClientUpdate,
    client_id: int = Path(gt=0),
    service: ClientService = Depends(get_client_service),
) -> ClientResponse:
    return service.update_client(client_id, client_data)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int = Path(gt=0),
    service: ClientService = Depends(get_client_service),
) -> None:
    service.delete_client(client_id)