"""Recipient application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.core.pagination import PaginationParams
from app.modules.destinataires.mapper import to_response
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)

logger = logging.getLogger(__name__)


class DestinataireService:
    """Create, read, update, and delete recipients."""

    def __init__(self, repository: DestinataireRepository) -> None:
        self.repository = repository

    def create_destinataire(
        self,
        destinataire_data: DestinataireCreate,
    ) -> DestinataireResponse:
        destinataire = Destinataire(**destinataire_data.model_dump())
        try:
            self.repository.create(destinataire)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Recipient conflicts with existing data"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Recipient created: id=%s", destinataire.id)
        return to_response(destinataire)

    def get_destinataire(self, destinataire_id: int) -> DestinataireResponse:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException("Recipient not found")
        return to_response(destinataire)

    def get_all_destinataires(
        self,
        pagination: PaginationParams,
        sort_by: str = "id",
    ) -> list[DestinataireResponse]:
        try:
            rows = self.repository.get_all(
                skip=pagination.offset,
                limit=pagination.page_size,
                sort_by=sort_by,
                sort_order=pagination.sort_order,
            )
        except ValueError as exc:
            raise BadRequestException(str(exc)) from exc
        return [to_response(row) for row in rows]

    def update_destinataire(
        self,
        destinataire_id: int,
        destinataire_data: DestinataireUpdate,
    ) -> DestinataireResponse:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException("Recipient not found")

        updates = destinataire_data.model_dump(exclude_unset=True)
        if not updates:
            return to_response(destinataire)
        for field, value in updates.items():
            if value is None:
                raise BadRequestException(f"{field} cannot be null")
            setattr(destinataire, field, value)

        try:
            self.repository.update(destinataire)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Recipient update conflicts with existing data"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Recipient updated: id=%s", destinataire_id)
        return to_response(destinataire)

    def delete_destinataire(self, destinataire_id: int) -> None:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException("Recipient not found")
        if self.repository.has_parcels(destinataire_id):
            raise ConflictException("Recipient is referenced by existing parcels")

        try:
            self.repository.delete(destinataire)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Recipient is referenced by existing parcels"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Recipient deleted: id=%s", destinataire_id)