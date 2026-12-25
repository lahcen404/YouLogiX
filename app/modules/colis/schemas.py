"""Pydantic schemas for parcels."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.utils.enums import ParcelStatus, Priority


class ColisCreate(BaseModel):
    """Data required to create a parcel."""

    description: str = Field(min_length=1)
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    priorite: Priority = Priority.NORMAL
    ville_destination: str = Field(min_length=1, max_length=100)
    id_livreur: int | None = Field(default=None, gt=0)
    id_client_expediteur: int | None = Field(default=None, gt=0)
    id_destinataire: int = Field(gt=0)
    id_zone: int = Field(gt=0)


class ColisUpdate(BaseModel):
    """Data allowed when updating a parcel."""

    description: str | None = Field(default=None, min_length=1)
    poids: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    statut: ParcelStatus | None = None
    priorite: Priority | None = None
    ville_destination: str | None = Field(default=None, min_length=1, max_length=100)
    id_livreur: int | None = Field(default=None, gt=0)
    id_client_expediteur: int | None = Field(default=None, gt=0)
    id_destinataire: int | None = Field(default=None, gt=0)
    id_zone: int | None = Field(default=None, gt=0)


class ColisResponse(BaseModel):
    """Parcel data returned by the API."""

    id: int
    description: str
    poids: Decimal
    statut: ParcelStatus
    priorite: Priority
    ville_destination: str
    id_livreur: int | None
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int

    model_config = ConfigDict(from_attributes=True)


class PublicColisStatusResponse(BaseModel):
    """Minimal parcel tracking information available without authentication."""

    statut: ParcelStatus
    last_status_update: datetime | None
    ville_destination: str