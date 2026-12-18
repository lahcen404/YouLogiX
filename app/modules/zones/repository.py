"""Database access for delivery zones."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone


class ZoneRepository:
    """Run database queries for zones."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()
        return zone

    def get_by_id(self, zone_id: int) -> Zone | None:
        return self.db.scalar(select(Zone).where(Zone.id == zone_id))

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        return self.db.scalar(select(Zone).where(Zone.code_postal == code_postal))

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_by: str = "id",
        sort_order: str = "asc",
    ) -> list[Zone]:
        sort_columns = {
            "id": Zone.id,
            "nom": Zone.nom,
            "code_postal": Zone.code_postal,
        }
        column = sort_columns.get(sort_by)
        if column is None:
            raise ValueError("Unknown zone sort field")

        statement = select(Zone)
        if sort_order == "desc":
            statement = statement.order_by(column.desc())
        elif sort_order == "asc":
            statement = statement.order_by(column.asc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.flush()

    def has_drivers_or_parcels(self, zone_id: int) -> bool:
        driver = self.db.scalar(
            select(Livreur.id)
            .where(Livreur.zone_assignee_id == zone_id)
            .limit(1)
        )
        if driver is not None:
            return True

        parcel = self.db.scalar(
            select(Colis.id).where(Colis.id_zone == zone_id).limit(1)
        )
        return parcel is not None