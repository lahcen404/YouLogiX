"""Database access for delivery drivers."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.historique.models import HistoriqueStatut
from app.modules.livreurs.models import Livreur


class LivreurRepository:
    """Run database queries for drivers."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        return self.db.scalar(select(Livreur).where(Livreur.id == livreur_id))

    def get_by_user_id(self, user_id: int) -> Livreur | None:
        return self.db.scalar(select(Livreur).where(Livreur.user_id == user_id))

    def get_by_zone_id(
        self,
        zone_id: int,
        skip: int = 0,
        limit: int = 100,
        sort_order: str = "asc",
    ) -> list[Livreur]:
        statement = select(Livreur).where(Livreur.zone_assignee_id == zone_id)
        if sort_order == "desc":
            statement = statement.order_by(Livreur.id.desc())
        elif sort_order == "asc":
            statement = statement.order_by(Livreur.id.asc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_by: str = "id",
        sort_order: str = "asc",
    ) -> list[Livreur]:
        sort_columns = {
            "id": Livreur.id,
            "nom": Livreur.nom,
            "prenom": Livreur.prenom,
        }
        column = sort_columns.get(sort_by)
        if column is None:
            raise ValueError("Unknown driver sort field")

        statement = select(Livreur)
        if sort_order == "desc":
            statement = statement.order_by(column.desc())
        elif sort_order == "asc":
            statement = statement.order_by(column.asc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.flush()

    def has_parcels_or_history(self, livreur_id: int) -> bool:
        parcel = self.db.scalar(
            select(Colis.id)
            .where(Colis.id_livreur == livreur_id)
            .limit(1)
        )
        if parcel is not None:
            return True

        history = self.db.scalar(
            select(HistoriqueStatut.id)
            .where(HistoriqueStatut.id_livreur == livreur_id)
            .limit(1)
        )
        return history is not None