"""Pydantic schemas for recipients."""

from pydantic import BaseModel, ConfigDict, Field


class DestinataireCreate(BaseModel):
    """Data required to create a recipient."""

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    telephone: str = Field(min_length=1, max_length=20)
    adresse: str = Field(min_length=1, max_length=255)


class DestinataireUpdate(BaseModel):
    """Data allowed when updating a recipient."""

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    email: str | None = Field(default=None, min_length=3, max_length=255)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    adresse: str | None = Field(default=None, min_length=1, max_length=255)


class DestinataireResponse(BaseModel):
    """Recipient data returned by the API."""

    id: int
    nom: str
    prenom: str
    email: str
    telephone: str
    adresse: str

    model_config = ConfigDict(from_attributes=True)