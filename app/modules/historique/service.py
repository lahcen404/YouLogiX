"""Parcel status history application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.modules.historique.mapper import to_response
from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import (
    HistoriqueStatutCreate,
    HistoriqueStatutResponse,
)

logger = logging.getLogger(__name__)


class HistoriqueService:
    """Create and read status history."""

    def __init__(self, repository: HistoriqueRepository) -> None:
        self.repository = repository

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

    def get_historique(self, historique_id: int) -> HistoriqueStatutResponse:
        historique = self.repository.get_by_id(historique_id)
        if historique is None:
            raise NotFoundException("Status history entry not found")
        return to_response(historique)

    def get_historique_by_colis(
        self,
        colis_id: int,
        pagination: PaginationParams,
    ) -> list[HistoriqueStatutResponse]:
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
    ) -> list[HistoriqueStatutResponse]:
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
    ) -> list[HistoriqueStatutResponse]:
        rows = self.repository.get_all(
            skip=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order,
        )
        return [to_response(row) for row in rows]