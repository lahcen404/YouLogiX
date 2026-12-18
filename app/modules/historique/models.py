"""Parcel status history database model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.utils.enums import ParcelStatus

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.livreurs.models import Livreur


class HistoriqueStatut(Base):
    """A recorded parcel status change."""

    __tablename__ = "historique_statuts"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id"), nullable=False)
    ancien_statut: Mapped[ParcelStatus | None] = mapped_column(
        Enum(
            ParcelStatus,
            name="parcel_status",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        nullable=True,
    )
    nouveau_statut: Mapped[ParcelStatus] = mapped_column(
        Enum(
            ParcelStatus,
            name="parcel_status",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        nullable=False,
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id"),
        nullable=True,
    )

    colis: Mapped[Colis] = relationship(back_populates="historique_statuts")
    livreur: Mapped[Livreur | None] = relationship(
        back_populates="historique_statuts"
    )
