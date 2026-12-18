"""Client application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.core.pagination import PaginationParams
from app.modules.clients.mapper import to_response
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate

logger = logging.getLogger(__name__)


class ClientService:
    """Create, read, update, and delete clients."""

    def __init__(self, repository: ClientRepository) -> None:
        self.repository = repository

    def create_client(self, client_data: ClientCreate) -> ClientResponse:
        if self.repository.get_by_email(client_data.email) is not None:
            raise ConflictException("A client with this email already exists")

        try:
            client = Client(**client_data.model_dump())
            self.repository.create(client)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "A client with this email already exists"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Client created: id=%s", client.id)
        return to_response(client)

    def get_client(self, client_id: int) -> ClientResponse:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException("Client not found")
        return to_response(client)

    def get_client_by_email(self, email: str) -> ClientResponse:
        client = self.repository.get_by_email(email)
        if client is None:
            raise NotFoundException("Client not found")
        return to_response(client)

    def get_all_clients(
        self,
        pagination: PaginationParams,
        sort_by: str = "id",
    ) -> list[ClientResponse]:
        try:
            clients = self.repository.get_all(
                skip=pagination.offset,
                limit=pagination.page_size,
                sort_by=sort_by,
                sort_order=pagination.sort_order,
            )
        except ValueError as exc:
            raise BadRequestException(str(exc)) from exc
        return [to_response(client) for client in clients]

    def update_client(
        self,
        client_id: int,
        client_data: ClientUpdate,
    ) -> ClientResponse:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException("Client not found")

        updates = client_data.model_dump(exclude_unset=True)
        if not updates:
            return to_response(client)
        for field, value in updates.items():
            if value is None:
                raise BadRequestException(f"{field} cannot be null")

        if "email" in updates:
            existing = self.repository.get_by_email(updates["email"])
            if existing is not None and existing.id != client_id:
                raise ConflictException("A client with this email already exists")

        for field, value in updates.items():
            setattr(client, field, value)

        try:
            self.repository.update(client)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Client update conflicts with existing data"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Client updated: id=%s", client_id)
        return to_response(client)

    def delete_client(self, client_id: int) -> None:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException("Client not found")
        if self.repository.has_parcels(client_id):
            raise ConflictException("Client is referenced by existing parcels")

        try:
            self.repository.delete(client)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Client is referenced by existing parcels"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Client deleted: id=%s", client_id)
