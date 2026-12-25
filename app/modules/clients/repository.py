"""Database access for clients."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.clients.models import Client


class ClientRepository:
    """Run database queries for clients."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, client: Client) -> Client:
        self.db.add(client)
        self.db.flush()
        return client

    def get_by_id(self, client_id: int) -> Client | None:
        return self.db.scalar(select(Client).where(Client.id == client_id))

    def get_by_email(self, email: str) -> Client | None:
        return self.db.scalar(select(Client).where(Client.email == email))

    def get_by_user_id(self, user_id: int) -> Client | None:
        return self.db.scalar(select(Client).where(Client.user_id == user_id))

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_by: str = "id",
        sort_order: str = "asc",
    ) -> list[Client]:
        sort_columns = {
            "id": Client.id,
            "nom": Client.nom,
            "prenom": Client.prenom,
            "email": Client.email,
        }
        column = sort_columns.get(sort_by)
        if column is None:
            raise ValueError("Unknown client sort field")

        statement = select(Client)
        if sort_order == "desc":
            statement = statement.order_by(column.desc())
        elif sort_order == "asc":
            statement = statement.order_by(column.asc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(self, client: Client) -> Client:
        self.db.add(client)
        self.db.flush()
        return client

    def delete(self, client: Client) -> None:
        self.db.delete(client)
        self.db.flush()

    def has_parcels(self, client_id: int) -> bool:
        statement = (
            select(Colis.id)
            .where(Colis.id_client_expediteur == client_id)
            .limit(1)
        )
        return self.db.scalar(statement) is not None