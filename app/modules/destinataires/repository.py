"""Database access for recipients."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.destinataires.models import Destinataire


class DestinataireRepository:
    """Run database queries for recipients."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.flush()
        return destinataire

    def get_by_id(self, destinataire_id: int) -> Destinataire | None:
        return self.db.scalar(
            select(Destinataire).where(Destinataire.id == destinataire_id)
        )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_by: str = "id",
        sort_order: str = "asc",
    ) -> list[Destinataire]:
        sort_columns = {
            "id": Destinataire.id,
            "nom": Destinataire.nom,
            "prenom": Destinataire.prenom,
        }
        column = sort_columns.get(sort_by)
        if column is None:
            raise ValueError("Unknown recipient sort field")

        statement = select(Destinataire)
        if sort_order == "desc":
            statement = statement.order_by(column.desc())
        elif sort_order == "asc":
            statement = statement.order_by(column.asc())
        else:
            raise ValueError("sort_order must be 'asc' or 'desc'")

        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def update(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.flush()
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.flush()

    def has_parcels(self, destinataire_id: int) -> bool:
        statement = (
            select(Colis.id)
            .where(Colis.id_destinataire == destinataire_id)
            .limit(1)
        )
        return self.db.scalar(statement) is not None