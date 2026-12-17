"""Database access for delivery zones."""

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone


class ZoneRepository:
    """Perform database operations for delivery zones."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, zone: Zone) -> Zone:
        """Add a zone and flush to populate generated fields."""
        self.db.add(zone)
        self.db.flush()
        return zone

    def get_by_id(self, zone_id: int) -> Zone | None:
        """Return a zone by primary key, or None if it does not exist."""
        return self.db.scalar(select(Zone).where(Zone.id == zone_id))

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Zone]:
        """Return zones with offset-based pagination."""
        statement = select(Zone).offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(
        self,
        zone_id: int,
        updates: Mapping[str, object],
    ) -> Zone | None:
        """Update mapped zone columns and return None if not found."""
        zone = self.get_by_id(zone_id)
        if zone is None:
            return None

        for field, value in updates.items():
            if field == "id" or field not in Zone.__table__.columns:
                raise ValueError(f"{field!r} is not an updatable Zone column")
            setattr(zone, field, value)

        self.db.flush()
        return zone

    def delete(self, zone_id: int) -> Zone | None:
        """Delete and return a zone, or None if it does not exist."""
        zone = self.get_by_id(zone_id)
        if zone is None:
            return None

        self.db.delete(zone)
        self.db.flush()
        return zone