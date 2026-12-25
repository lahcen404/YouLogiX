
"""Database access for users."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.utilisateurs.models import Utilisateur


class UtilisateurRepository:
    """Run database queries for users."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        self.db.flush()
        return utilisateur

    def get_by_id(self, user_id: int) -> Utilisateur | None:
        statement = select(Utilisateur).where(Utilisateur.id == user_id)
        return self.db.scalar(statement)

    def get_by_email(self, email: str) -> Utilisateur | None:
        statement = select(Utilisateur).where(Utilisateur.email == email)
        return self.db.scalar(statement)

    def update(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        self.db.flush()
        return utilisateur
