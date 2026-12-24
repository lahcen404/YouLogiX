"""Driver database model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.historique.models import HistoriqueStatut
    from app.modules.zones.models import Zone
    from app.modules.utilisateurs import Utilisateur


class Livreur(Base):
    """A parcel delivery driver."""

    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    telephone: Mapped[str] = mapped_column(String(20), nullable=False)
    vehicule: Mapped[str] = mapped_column(String(100), nullable=False)

    zone_assignee_id: Mapped[int | None] = mapped_column(
        ForeignKey("zones.id"),
        nullable=True,
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("utilisateurs.id", ondelete="SET NULL"),
        unique=True,
        nullable=True
    )


    utilisateur: Mapped["Utilisateur | None"] = relationship(back_populates="livreur")

    zone: Mapped[Zone | None] = relationship(back_populates="livreurs")
    colis: Mapped[list[Colis]] = relationship(
        back_populates="livreur",
        passive_deletes=True,
    )
    historique_statuts: Mapped[list[HistoriqueStatut]] = relationship(
        back_populates="livreur",
        passive_deletes=True,
    )
