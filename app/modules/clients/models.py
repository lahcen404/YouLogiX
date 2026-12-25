"""Client database model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey,String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.utilisateurs.models import Utilisateur


class Client(Base):
    """A parcel sender."""

    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    telephone: Mapped[str] = mapped_column(String(20), nullable=False)
    adresse: Mapped[str] = mapped_column(String(255), nullable=False)

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("utilisateurs.id", ondelete="SET NULL"), 
        unique=True,
        nullable=True
    )

    utilisateur: Mapped["Utilisateur | None"] = relationship(back_populates="client")


    colis: Mapped[list[Colis]] = relationship(
        back_populates="client_expediteur",
        passive_deletes=True,
    )
