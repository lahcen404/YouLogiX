"""Database access for parcel status history."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.historique.models import HistoriqueStatut


class HistoriqueRepository:
    """Run database queries for status history."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, historique: HistoriqueStatut) -> HistoriqueStatut:
        self.db.add(historique)
        self.db.flush()
        return historique

    def get_by_id(self, historique_id: int) -> HistoriqueStatut | None:
        return self.db.scalar(
            select(HistoriqueStatut).where(HistoriqueStatut.id == historique_id)
        )

    def get_by_parcel_id(
        self,
        colis_id: int,
        skip: int = 0,
        limit: int = 100,
        sort_order: str = "desc",
    ) -> list[HistoriqueStatut]:
        statement = select(HistoriqueStatut).where(
            HistoriqueStatut.id_colis == colis_id
        )
        if sort_order == "asc":
            statement = statement.order_by(HistoriqueStatut.timestamp.asc())
        elif sort_order == "desc":
            statement = statement.order_by(HistoriqueStatut.timestamp.desc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def get_by_driver_id(
        self,
        livreur_id: int,
        skip: int = 0,
        limit: int = 100,
        sort_order: str = "desc",
    ) -> list[HistoriqueStatut]:
        statement = select(HistoriqueStatut).where(
            HistoriqueStatut.id_livreur == livreur_id
        )
        if sort_order == "asc":
            statement = statement.order_by(HistoriqueStatut.timestamp.asc())
        elif sort_order == "desc":
            statement = statement.order_by(HistoriqueStatut.timestamp.desc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_order: str = "desc",
    ) -> list[HistoriqueStatut]:
        if sort_order == "asc":
            statement = select(HistoriqueStatut).order_by(
                HistoriqueStatut.timestamp.asc()
            )
        elif sort_order == "desc":
            statement = select(HistoriqueStatut).order_by(
                HistoriqueStatut.timestamp.desc()
            )
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())
