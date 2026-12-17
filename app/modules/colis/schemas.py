"""Pydantic schemas for parcels."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.utils.enums import ParcelStatus, Priority


class ColisCreate(BaseModel):
    """Data required to create a parcel."""

    description: str
    poids: Decimal = Field(max_digits=10, decimal_places=2)
    statut: ParcelStatus = ParcelStatus.CREATED
    priorite: Priority = Priority.NORMAL
    ville_destination: str = Field(max_length=100)
    id_livreur: int | None = None
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int


class ColisUpdate(BaseModel):
    """Data allowed when updating a parcel."""

    description: str | None = None
    poids: Decimal | None = Field(
        default=None,
        max_digits=10,
        decimal_places=2,
    )
    statut: ParcelStatus | None = None
    priorite: Priority | None = None
    ville_destination: str | None = Field(default=None, max_length=100)
    id_livreur: int | None = None
    id_client_expediteur: int | None = None
    id_destinataire: int | None = None
    id_zone: int | None = None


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