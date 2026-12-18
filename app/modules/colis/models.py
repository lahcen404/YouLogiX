"""Parcel database model."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.utils.enums import ParcelStatus, Priority

if TYPE_CHECKING:
    from app.modules.clients.models import Client
    from app.modules.destinataires.models import Destinataire
    from app.modules.historique.models import HistoriqueStatut
    from app.modules.livreurs.models import Livreur
    from app.modules.zones.models import Zone


class Colis(Base):
    """A parcel sent through the delivery system."""

    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    statut: Mapped[ParcelStatus] = mapped_column(
        Enum(
            ParcelStatus,
            name="parcel_status",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        nullable=False,
        default=ParcelStatus.CREATED,
    )
    priorite: Mapped[Priority] = mapped_column(
        Enum(
            Priority,
            name="priority",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        nullable=False,
        default=Priority.NORMAL,
    )
    ville_destination: Mapped[str] = mapped_column(String(100), nullable=False)
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id"),
        nullable=True,
    )
    id_client_expediteur: Mapped[int] = mapped_column(
        ForeignKey("clients.id"),
        nullable=False,
    )
    id_destinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id"),
        nullable=False,
    )
    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id"), nullable=False)

    client_expediteur: Mapped[Client] = relationship(
        back_populates="colis",
    )
    destinataire: Mapped[Destinataire] = relationship(back_populates="colis")
    livreur: Mapped[Livreur | None] = relationship(back_populates="colis")
    zone: Mapped[Zone] = relationship(back_populates="colis")
    historique_statuts: Mapped[list[HistoriqueStatut]] = relationship(
        back_populates="colis",
        passive_deletes=True,
    )
