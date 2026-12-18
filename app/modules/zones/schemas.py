"""Pydantic schemas for delivery zones."""

from pydantic import BaseModel, ConfigDict, Field


class ZoneCreate(BaseModel):
    """Data required to create a delivery zone."""

    nom: str = Field(min_length=1, max_length=100)
    code_postal: str = Field(min_length=1, max_length=10)


class ZoneUpdate(BaseModel):
    """Data allowed when updating a delivery zone."""

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    code_postal: str | None = Field(default=None, min_length=1, max_length=10)


class ZoneResponse(BaseModel):
    """Delivery zone data returned by the API."""

    id: int
    nom: str
    code_postal: str

    model_config = ConfigDict(from_attributes=True)