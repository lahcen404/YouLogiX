"""Database access for clients."""

from collections.abc import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.clients.models import Client


class ClientRepository:
    """Perform database operations for clients."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, client: Client) -> Client:
        """Add a client and flush to populate generated fields."""
        self.db.add(client)
        self.db.flush()
        return client

    def get_by_id(self, client_id: int) -> Client | None:
        """Return a client by primary key, or None if it does not exist."""
        return self.db.scalar(select(Client).where(Client.id == client_id))

    def get_by_email(self, email: str) -> Client | None:
        """Return a client by its unique email address."""
        return self.db.scalar(select(Client).where(Client.email == email))

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Client]:
        """Return clients with offset-based pagination."""
        statement = select(Client).offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(
        self,
        client_id: int,
        updates: Mapping[str, object],
    ) -> Client | None:
        """Update mapped client columns and return None if not found."""
        client = self.get_by_id(client_id)
        if client is None:
            return None

        for field, value in updates.items():
            if field == "id" or field not in Client.__table__.columns:
                raise ValueError(f"{field!r} is not an updatable Client column")
            setattr(client, field, value)

        self.db.flush()
        return client

    def delete(self, client_id: int) -> Client | None:
        """Delete and return a client, or None if it does not exist."""
        client = self.get_by_id(client_id)
        if client is None:
            return None

        self.db.delete(client)
        self.db.flush()
        return client