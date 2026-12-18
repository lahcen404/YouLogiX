"""Driver application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.core.pagination import PaginationParams
from app.modules.livreurs.mapper import to_response
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)

logger = logging.getLogger(__name__)


class LivreurService:
    """Create, read, update, and delete drivers."""

    def __init__(self, repository: LivreurRepository) -> None:
        self.repository = repository

    def create_livreur(self, livreur_data: LivreurCreate) -> LivreurResponse:
        livreur = Livreur(**livreur_data.model_dump())
        try:
            self.repository.create(livreur)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException("The assigned zone does not exist") from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Driver created: id=%s", livreur.id)
        return to_response(livreur)

    def get_livreur(self, livreur_id: int) -> LivreurResponse:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException("Driver not found")
        return to_response(livreur)

    def get_livreurs_by_zone(
        self,
        zone_id: int,
        pagination: PaginationParams,
    ) -> list[LivreurResponse]:
        try:
            rows = self.repository.get_by_zone_id(
                zone_id,
                skip=pagination.offset,
                limit=pagination.page_size,
                sort_order=pagination.sort_order,
            )
        except ValueError as exc:
            raise BadRequestException(str(exc)) from exc
        return [to_response(row) for row in rows]

    def get_all_livreurs(
        self,
        pagination: PaginationParams,
        sort_by: str = "id",
    ) -> list[LivreurResponse]:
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

    def update_livreur(
        self,
        livreur_id: int,
        livreur_data: LivreurUpdate,
    ) -> LivreurResponse:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException("Driver not found")

        updates = livreur_data.model_dump(exclude_unset=True)
        if not updates:
            return to_response(livreur)
        for field, value in updates.items():
            if value is None and field != "zone_assignee_id":
                raise BadRequestException(f"{field} cannot be null")
            setattr(livreur, field, value)

        try:
            self.repository.update(livreur)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException("The assigned zone does not exist") from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Driver updated: id=%s", livreur_id)
        return to_response(livreur)

    def delete_livreur(self, livreur_id: int) -> None:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException("Driver not found")
        if self.repository.has_parcels_or_history(livreur_id):
            raise ConflictException(
                "Driver is referenced by parcels or status history"
            )

        try:
            self.repository.delete(livreur)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Driver is referenced by parcels or status history"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Driver deleted: id=%s", livreur_id)