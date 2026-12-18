"""Recipient database model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis


class Destinataire(Base):
    """A parcel recipient."""

    __tablename__ = "destinataires"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    telephone: Mapped[str] = mapped_column(String(20), nullable=False)
    adresse: Mapped[str] = mapped_column(String(255), nullable=False)

    colis: Mapped[list[Colis]] = relationship(
        back_populates="destinataire",
        passive_deletes=True,
    )
