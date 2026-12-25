"""Parcel application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.core.pagination import PaginationParams
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository
from app.modules.colis.mapper import to_response
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisCreate,
    ColisResponse,
    ColisUpdate,
    PublicColisStatusResponse,
)
from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.repository import HistoriqueRepository
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.utilisateurs.models import Utilisateur
from app.utils.enums import ParcelStatus, Priority
from app.utils.enums.user_role import UserRole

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
        client_repository: ClientRepository,
        livreur_repository: LivreurRepository,
    ) -> None:
        repositories = (
            historique_repository,
            client_repository,
            livreur_repository,
        )
        if any(item.db is not repository.db for item in repositories):
            raise ValueError("All repositories must use the same database session")
        self.repository = repository
        self.historique_repository = historique_repository
        self.client_repository = client_repository
        self.livreur_repository = livreur_repository

    def _get_client_profile(self, user: Utilisateur) -> Client:
        client = self.client_repository.get_by_user_id(user.id)
        if client is None:
            raise ForbiddenException("No sender profile is linked to this account")
        return client

    def _get_driver_profile(self, user: Utilisateur) -> Livreur:
        driver = self.livreur_repository.get_by_user_id(user.id)
        if driver is None:
            raise ForbiddenException("No driver profile is linked to this account")
        return driver

    def _check_parcel_access(self, colis: Colis, user: Utilisateur) -> None:
        if user.role == UserRole.MANAGER:
            return
        if user.role == UserRole.SENDER:
            client = self._get_client_profile(user)
            if colis.id_client_expediteur != client.id:
                raise ForbiddenException("You cannot access this parcel")
            return
        if user.role == UserRole.DRIVER:
            driver = self._get_driver_profile(user)
            if colis.id_livreur != driver.id:
                raise ForbiddenException("You cannot access this parcel")
            return
        raise ForbiddenException()

    def create_colis(
        self,
        colis_data: ColisCreate,
        current_user: Utilisateur,
    ) -> ColisResponse:
        if current_user.role == UserRole.SENDER:
            sender = self._get_client_profile(current_user)
            parcel_data = colis_data.model_dump()
            parcel_data["id_client_expediteur"] = sender.id
        elif current_user.role == UserRole.MANAGER:
            parcel_data = colis_data.model_dump()
            if parcel_data["id_client_expediteur"] is None:
                raise BadRequestException("A sender must be selected")
        else:
            raise ForbiddenException()

        colis = Colis(**parcel_data)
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

    def get_colis(
        self,
        colis_id: int,
        current_user: Utilisateur,
    ) -> ColisResponse:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Parcel not found")
        self._check_parcel_access(colis, current_user)
        return to_response(colis)

    def get_all_colis(
        self,
        current_user: Utilisateur,
        pagination: PaginationParams,
        sort_by: str = "id",
        status: ParcelStatus | None = None,
        zone_id: int | None = None,
        ville_destination: str | None = None,
        priorite: Priority | None = None,
        livreur_id: int | None = None,
    ) -> list[ColisResponse]:
        client_id = None
        if current_user.role == UserRole.SENDER:
            client_id = self._get_client_profile(current_user).id
        elif current_user.role == UserRole.DRIVER:
            livreur_id = self._get_driver_profile(current_user).id
        elif current_user.role != UserRole.MANAGER:
            raise ForbiddenException()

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
                client_id=client_id,
            )
        except ValueError as exc:
            raise BadRequestException(str(exc)) from exc
        return [to_response(row) for row in rows]

    def get_colis_by_status(
        self,
        status: ParcelStatus,
        pagination: PaginationParams,
        current_user: Utilisateur,
    ) -> list[ColisResponse]:
        return self.get_all_colis(
            current_user=current_user,
            pagination=pagination,
            status=status,
        )

    def get_colis_by_zone(
        self,
        zone_id: int,
        pagination: PaginationParams,
        current_user: Utilisateur,
    ) -> list[ColisResponse]:
        return self.get_all_colis(
            current_user=current_user,
            pagination=pagination,
            zone_id=zone_id,
        )

    def get_colis_by_driver(
        self,
        livreur_id: int,
        pagination: PaginationParams,
        current_user: Utilisateur,
    ) -> list[ColisResponse]:
        if current_user.role == UserRole.DRIVER:
            own_driver_id = self._get_driver_profile(current_user).id
            if livreur_id != own_driver_id:
                raise ForbiddenException("You cannot access another driver's parcels")
        return self.get_all_colis(
            current_user=current_user,
            pagination=pagination,
            livreur_id=livreur_id,
        )

    def update_colis(
        self,
        colis_id: int,
        colis_data: ColisUpdate,
        current_user: Utilisateur,
    ) -> ColisResponse:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Parcel not found")
        self._check_parcel_access(colis, current_user)
        if current_user.role not in (UserRole.MANAGER, UserRole.DRIVER):
            raise ForbiddenException()

        updates = colis_data.model_dump(exclude_unset=True)
        driver = (
            self._get_driver_profile(current_user)
            if current_user.role == UserRole.DRIVER
            else None
        )
        if driver is not None and set(updates) - {"statut"}:
            raise ForbiddenException("Drivers may only update parcel status")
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
                        id_livreur=(
                            driver.id if driver is not None else colis.id_livreur
                        ),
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

    def delete_colis(
        self,
        colis_id: int,
        current_user: Utilisateur,
    ) -> None:
        if current_user.role != UserRole.MANAGER:
            raise ForbiddenException()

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

    def get_public_tracking(
        self,
        colis_id: int,
    ) -> PublicColisStatusResponse:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Parcel not found")

        history = self.historique_repository.get_by_parcel_id(
            colis_id,
            limit=1,
            sort_order="desc",
        )
        return PublicColisStatusResponse(
            statut=colis.statut,
            last_status_update=history[0].timestamp if history else None,
            ville_destination=colis.ville_destination,
        )