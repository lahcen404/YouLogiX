"""Database access for parcels."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.historique.models import HistoriqueStatut
from app.utils.enums import ParcelStatus, Priority


class ColisRepository:
    """Run database queries for parcels."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def get_by_id(self, colis_id: int) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.id == colis_id))

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_by: str = "id",
        sort_order: str = "asc",
        status: ParcelStatus | None = None,
        zone_id: int | None = None,
        city: str | None = None,
        priority: Priority | None = None,
        livreur_id: int | None = None,
        client_id: int | None = None,
    ) -> list[Colis]:
        sort_columns = {
            "id": Colis.id,
            "statut": Colis.statut,
            "priorite": Colis.priorite,
            "ville_destination": Colis.ville_destination,
            "poids": Colis.poids,
        }
        column = sort_columns.get(sort_by)
        if column is None:
            raise ValueError("Unknown parcel sort field")

        statement = select(Colis)
        if status is not None:
            statement = statement.where(Colis.statut == status)
        if zone_id is not None:
            statement = statement.where(Colis.id_zone == zone_id)
        if city:
            statement = statement.where(
                Colis.ville_destination.ilike(f"%{city}%")
            )
        if priority is not None:
            statement = statement.where(Colis.priorite == priority)
        if livreur_id is not None:
            statement = statement.where(Colis.id_livreur == livreur_id)
        if client_id is not None:
            statement = statement.where(
                Colis.id_client_expediteur == client_id
            )

        if sort_order == "desc":
            statement = statement.order_by(column.desc())
        elif sort_order == "asc":
            statement = statement.order_by(column.asc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.flush()

    def has_history(self, colis_id: int) -> bool:
        statement = (
            select(HistoriqueStatut.id)
            .where(HistoriqueStatut.id_colis == colis_id)
            .limit(1)
        )
        return self.db.scalar(statement) is not None