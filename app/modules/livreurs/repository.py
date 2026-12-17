"""Database access for delivery drivers."""

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.livreurs.models import Livreur


class LivreurRepository:
    """Perform database operations for drivers."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, livreur: Livreur) -> Livreur:
        """Add a driver and flush to populate generated fields."""
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        """Return a driver by primary key, or None if it does not exist."""
        return self.db.scalar(select(Livreur).where(Livreur.id == livreur_id))

    def get_by_zone_id(
        self,
        zone_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Livreur]:
        """Return drivers assigned to a zone."""
        statement = (
            select(Livreur)
            .where(Livreur.zone_assignee_id == zone_id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Livreur]:
        """Return drivers with offset-based pagination."""
        statement = select(Livreur).offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(
        self,
        livreur_id: int,
        updates: Mapping[str, object],
    ) -> Livreur | None:
        """Update mapped driver columns and return None if not found."""
        livreur = self.get_by_id(livreur_id)
        if livreur is None:
            return None

        for field, value in updates.items():
            if field == "id" or field not in Livreur.__table__.columns:
                raise ValueError(f"{field!r} is not an updatable Livreur column")
            setattr(livreur, field, value)

        self.db.flush()
        return livreur

    def delete(self, livreur_id: int) -> Livreur | None:
        """Delete and return a driver, or None if it does not exist."""
        livreur = self.get_by_id(livreur_id)
        if livreur is None:
            return None

        self.db.delete(livreur)
        self.db.flush()
        return livreur