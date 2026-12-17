"""Database access for recipients."""

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.destinataires.models import Destinataire


class DestinataireRepository:
    """Perform database operations for recipients."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, destinataire: Destinataire) -> Destinataire:
        """Add a recipient and flush to populate generated fields."""
        self.db.add(destinataire)
        self.db.flush()
        return destinataire

    def get_by_id(self, destinataire_id: int) -> Destinataire | None:
        """Return a recipient by primary key, or None if it does not exist."""
        return self.db.scalar(
            select(Destinataire).where(Destinataire.id == destinataire_id)
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Destinataire]:
        """Return recipients with offset-based pagination."""
        statement = select(Destinataire).offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(
        self,
        destinataire_id: int,
        updates: Mapping[str, object],
    ) -> Destinataire | None:
        """Update mapped recipient columns and return None if not found."""
        destinataire = self.get_by_id(destinataire_id)
        if destinataire is None:
            return None

        for field, value in updates.items():
            if field == "id" or field not in Destinataire.__table__.columns:
                raise ValueError(
                    f"{field!r} is not an updatable Destinataire column"
                )
            setattr(destinataire, field, value)

        self.db.flush()
        return destinataire

    def delete(self, destinataire_id: int) -> Destinataire | None:
        """Delete and return a recipient, or None if it does not exist."""
        destinataire = self.get_by_id(destinataire_id)
        if destinataire is None:
            return None

        self.db.delete(destinataire)
        self.db.flush()
        return destinataire