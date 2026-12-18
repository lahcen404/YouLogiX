"""Parcel application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.core.pagination import PaginationParams
from app.modules.colis.mapper import to_response
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisCreate, ColisResponse, ColisUpdate
from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.repository import HistoriqueRepository
from app.utils.enums import ParcelStatus, Priority

logger = logging.getLogger(__name__)

NEXT_STATUS = {
    ParcelStatus.CREATED: ParcelStatus.COLLECTED,
    ParcelStatus.COLLECTED: ParcelStatus.IN_STOCK,
    ParcelStatus.IN_STOCK: ParcelStatus.IN_TRANSIT,
    ParcelStatus.IN_TRANSIT: ParcelStatus.DELIVERED,
}


class ColisService:
    """Create, read, update, and delete parcels."""

    def __init__(
        self,
        repository: ColisRepository,
        historique_repository: HistoriqueRepository,
    ) -> None:
        if repository.db is not historique_repository.db:
            raise ValueError("Both repositories must use the same database session")
        self.repository = repository
        self.historique_repository = historique_repository

    def create_colis(self, colis_data: ColisCreate) -> ColisResponse:
        colis = Colis(**colis_data.model_dump())
        try:
            self.repository.create(colis)
            self.historique_repository.create(
                HistoriqueStatut(
                    id_colis=colis.id,
                    ancien_statut=None,
                    nouveau_statut=colis.statut,
                    id_livreur=colis.id_livreur,
                )
            )
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Parcel references a missing client, recipient, driver, or zone"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Parcel created: id=%s", colis.id)
        return to_response(colis)

    def get_colis(self, colis_id: int) -> ColisResponse:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Parcel not found")
        return to_response(colis)

    def get_all_colis(
        self,
        pagination: PaginationParams,
        sort_by: str = "id",
        status: ParcelStatus | None = None,
        zone_id: int | None = None,
        ville_destination: str | None = None,
        priorite: Priority | None = None,
        livreur_id: int | None = None,
    ) -> list[ColisResponse]:
        try:
            rows = self.repository.get_all(
                skip=pagination.offset,
                limit=pagination.page_size,
                sort_by=sort_by,
                sort_order=pagination.sort_order,
                status=status,
                zone_id=zone_id,
                city=ville_destination,
                priority=priorite,
                livreur_id=livreur_id,
            )
        except ValueError as exc:
            raise BadRequestException(str(exc)) from exc
        return [to_response(row) for row in rows]

    def get_colis_by_status(
        self,
        status: ParcelStatus,
        pagination: PaginationParams,
    ) -> list[ColisResponse]:
        rows = self.repository.get_all(
            skip=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order,
            status=status,
        )
        return [to_response(row) for row in rows]

    def get_colis_by_zone(
        self,
        zone_id: int,
        pagination: PaginationParams,
    ) -> list[ColisResponse]:
        rows = self.repository.get_all(
            skip=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order,
            zone_id=zone_id,
        )
        return [to_response(row) for row in rows]

    def get_colis_by_driver(
        self,
        livreur_id: int,
        pagination: PaginationParams,
    ) -> list[ColisResponse]:
        rows = self.repository.get_all(
            skip=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order,
            livreur_id=livreur_id,
        )
        return [to_response(row) for row in rows]

    def update_colis(
        self,
        colis_id: int,
        colis_data: ColisUpdate,
    ) -> ColisResponse:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Parcel not found")

        updates = colis_data.model_dump(exclude_unset=True)
        if not updates:
            return to_response(colis)
        for field, value in updates.items():
            if value is None and field != "id_livreur":
                raise BadRequestException(f"{field} cannot be null")

        old_status = colis.statut
        new_status = updates.get("statut", old_status)
        if not isinstance(new_status, ParcelStatus):
            raise BadRequestException("Parcel status must be valid")
        if new_status != old_status and NEXT_STATUS.get(old_status) != new_status:
            raise BadRequestException(
                f"Invalid status change: {old_status} to {new_status}"
            )

        for field, value in updates.items():
            setattr(colis, field, value)

        try:
            self.repository.update(colis)
            if new_status != old_status:
                self.historique_repository.create(
                    HistoriqueStatut(
                        id_colis=colis.id,
                        ancien_statut=old_status,
                        nouveau_statut=new_status,
                        id_livreur=colis.id_livreur,
                    )
                )
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Parcel references a missing client, recipient, driver, or zone"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        if new_status != old_status:
            logger.info(
                "Parcel status changed: id=%s from=%s to=%s",
                colis_id,
                old_status,
                new_status,
            )
        if "id_livreur" in updates:
            logger.info("Parcel driver changed: id=%s", colis_id)
        return to_response(colis)

    def delete_colis(self, colis_id: int) -> None:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Parcel not found")
        if self.repository.has_history(colis_id):
            raise ConflictException(
                "A parcel with status history cannot be deleted"
            )

        try:
            self.repository.delete(colis)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "A parcel with status history cannot be deleted"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Parcel deleted: id=%s", colis_id)