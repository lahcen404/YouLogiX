"""Database access for parcels."""

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.utils.enums import ParcelStatus


class ColisRepository:
    """Perform database operations for parcels."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, colis: Colis) -> Colis:
        """Add a parcel and flush to populate generated fields."""
        self.db.add(colis)
        self.db.flush()
        return colis

    def get_by_id(self, colis_id: int) -> Colis | None:
        """Return a parcel by primary key, or None if it does not exist."""
        return self.db.scalar(select(Colis).where(Colis.id == colis_id))

    def get_by_status(
        self,
        status: ParcelStatus,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Colis]:
        """Return parcels with the specified status."""
        statement = (
            select(Colis)
            .where(Colis.statut == status)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_by_zone(
        self,
        zone_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Colis]:
        """Return parcels associated with a zone."""
        statement = (
            select(Colis)
            .where(Colis.id_zone == zone_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_by_driver(
        self,
        livreur_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Colis]:
        """Return parcels assigned to a driver."""
        statement = (
            select(Colis)
            .where(Colis.id_livreur == livreur_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Colis]:
        """Return parcels with offset-based pagination."""
        statement = select(Colis).offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(
        self,
        colis_id: int,
        updates: Mapping[str, object],
    ) -> Colis | None:
        """Update mapped parcel columns and return None if not found."""
        colis = self.get_by_id(colis_id)
        if colis is None:
            return None

        for field, value in updates.items():
            if field == "id" or field not in Colis.__table__.columns:
                raise ValueError(f"{field!r} is not an updatable Colis column")
            setattr(colis, field, value)

        self.db.flush()
        return colis

    def delete(self, colis_id: int) -> Colis | None:
        """Delete and return a parcel, or None if it does not exist."""
        colis = self.get_by_id(colis_id)
        if colis is None:
            return None

        self.db.delete(colis)
        self.db.flush()
        return colis