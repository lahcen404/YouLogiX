"""Pydantic schemas for parcel status history."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.utils.enums import ParcelStatus


class HistoriqueStatutCreate(BaseModel):
    """Data required to record a parcel status change."""

    id_colis: int = Field(gt=0)
    ancien_statut: ParcelStatus | None = None
    nouveau_statut: ParcelStatus
    id_livreur: int | None = Field(default=None, gt=0)


class HistoriqueStatutResponse(BaseModel):
    """Parcel status history data returned by the API."""

    id: int
    id_colis: int
    ancien_statut: ParcelStatus | None
    nouveau_statut: ParcelStatus
    timestamp: datetime
    id_livreur: int | None

    model_config = ConfigDict(from_attributes=True)