"""Parcel status history application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.core.pagination import PaginationParams
from app.modules.clients.repository import ClientRepository
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.historique.mapper import to_response
from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import (
    HistoriqueStatutCreate,
    HistoriqueStatutResponse,
)
from app.modules.livreurs.repository import LivreurRepository
from app.modules.utilisateurs.models import Utilisateur
from app.utils.enums.user_role import UserRole

logger = logging.getLogger(__name__)


class HistoriqueService:
    """Create and read status history."""

    def __init__(
        self,
        repository: HistoriqueRepository,
        colis_repository: ColisRepository,
        client_repository: ClientRepository,
        livreur_repository: LivreurRepository,
    ) -> None:
        repositories = (colis_repository, client_repository, livreur_repository)
        if any(item.db is not repository.db for item in repositories):
            raise ValueError("All repositories must use the same database session")
        self.repository = repository
        self.colis_repository = colis_repository
        self.client_repository = client_repository
        self.livreur_repository = livreur_repository

    def _check_parcel_access(self, colis: Colis, user: Utilisateur) -> None:
        if user.role == UserRole.MANAGER:
            return
        if user.role == UserRole.SENDER:
            client = self.client_repository.get_by_user_id(user.id)
            if client is None:
                raise ForbiddenException("No sender profile is linked to this account")
            if colis.id_client_expediteur != client.id:
                raise ForbiddenException("You cannot access this parcel history")
            return
        if user.role == UserRole.DRIVER:
            driver = self.livreur_repository.get_by_user_id(user.id)
            if driver is None:
                raise ForbiddenException("No driver profile is linked to this account")
            if colis.id_livreur != driver.id:
                raise ForbiddenException("You cannot access this parcel history")
            return
        raise ForbiddenException()

    def create_historique(
        self,
        historique_data: HistoriqueStatutCreate,
    ) -> HistoriqueStatutResponse:
        historique = HistoriqueStatut(**historique_data.model_dump())
        try:
            self.repository.create(historique)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "History references a missing parcel or driver"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Status history created: id=%s", historique.id)
        return to_response(historique)

    def get_historique(
        self,
        historique_id: int,
        current_user: Utilisateur,
    ) -> HistoriqueStatutResponse:
        historique = self.repository.get_by_id(historique_id)
        if historique is None:
            raise NotFoundException("Status history entry not found")
        colis = self.colis_repository.get_by_id(historique.id_colis)
        if colis is None:
            raise NotFoundException("Parcel not found")
        self._check_parcel_access(colis, current_user)
        return to_response(historique)

    def get_historique_by_colis(
        self,
        colis_id: int,
        pagination: PaginationParams,
        current_user: Utilisateur,
    ) -> list[HistoriqueStatutResponse]:
        colis = self.colis_repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Parcel not found")
        self._check_parcel_access(colis, current_user)
        rows = self.repository.get_by_parcel_id(
            colis_id,
            skip=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order,
        )
        return [to_response(row) for row in rows]

    def get_historique_by_livreur(
        self,
        livreur_id: int,
        pagination: PaginationParams,
        current_user: Utilisateur,
    ) -> list[HistoriqueStatutResponse]:
        if current_user.role == UserRole.DRIVER:
            driver = self.livreur_repository.get_by_user_id(current_user.id)
            if driver is None:
                raise ForbiddenException("No driver profile is linked to this account")
            if driver.id != livreur_id:
                raise ForbiddenException("You cannot access another driver's history")
        elif current_user.role != UserRole.MANAGER:
            raise ForbiddenException()

        rows = self.repository.get_by_driver_id(
            livreur_id,
            skip=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order,
        )
        return [to_response(row) for row in rows]

    def get_all_historique(
        self,
        pagination: PaginationParams,
        current_user: Utilisateur,
    ) -> list[HistoriqueStatutResponse]:
        if current_user.role != UserRole.MANAGER:
            raise ForbiddenException()

        rows = self.repository.get_all(
            skip=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order,
        )
        return [to_response(row) for row in rows]