"""Database access for parcel status history."""

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.historique.models import HistoriqueStatut


class HistoriqueRepository:
    """Perform database operations for parcel status history."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, historique: HistoriqueStatut) -> HistoriqueStatut:
        """Add a history record and flush to populate generated fields."""
        self.db.add(historique)
        self.db.flush()
        return historique

    def get_by_id(self, historique_id: int) -> HistoriqueStatut | None:
        """Return a history record by primary key, or None if not found."""
        return self.db.scalar(
            select(HistoriqueStatut).where(HistoriqueStatut.id == historique_id)
        )

    def get_by_parcel_id(
        self,
        colis_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[HistoriqueStatut]:
        """Return history records for a parcel, newest first."""
        statement = (
            select(HistoriqueStatut)
            .where(HistoriqueStatut.id_colis == colis_id)
            .order_by(HistoriqueStatut.timestamp.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_by_driver_id(
        self,
        livreur_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[HistoriqueStatut]:
        """Return history records made by a driver, newest first."""
        statement = (
            select(HistoriqueStatut)
            .where(HistoriqueStatut.id_livreur == livreur_id)
            .order_by(HistoriqueStatut.timestamp.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[HistoriqueStatut]:
        """Return history records with offset-based pagination."""
        statement = (
            select(HistoriqueStatut)
            .order_by(HistoriqueStatut.timestamp.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def update(
        self,
        historique_id: int,
        updates: Mapping[str, object],
    ) -> HistoriqueStatut | None:
        """Update mapped history columns and return None if not found."""
        historique = self.get_by_id(historique_id)
        if historique is None:
            return None

        for field, value in updates.items():
            if field == "id" or field not in HistoriqueStatut.__table__.columns:
                raise ValueError(
                    f"{field!r} is not an updatable HistoriqueStatut column"
                )
            setattr(historique, field, value)

        self.db.flush()
        return historique

    def delete(self, historique_id: int) -> HistoriqueStatut | None:
        """Delete a history record, or return None if it does not exist."""
        historique = self.get_by_id(historique_id)
        if historique is None:
            return None

        self.db.delete(historique)
        self.db.flush()
        return historique