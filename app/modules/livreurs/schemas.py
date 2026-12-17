"""Pydantic schemas for delivery drivers."""

from pydantic import BaseModel, ConfigDict, Field


class LivreurCreate(BaseModel):
    """Data required to create a driver."""

    nom: str = Field(max_length=100)
    prenom: str = Field(max_length=100)
    telephone: str = Field(max_length=20)
    vehicule: str = Field(max_length=100)
    zone_assignee_id: int | None = None


class LivreurUpdate(BaseModel):
    """Data allowed when updating a driver."""

    nom: str | None = Field(default=None, max_length=100)
    prenom: str | None = Field(default=None, max_length=100)
    telephone: str | None = Field(default=None, max_length=20)
    vehicule: str | None = Field(default=None, max_length=100)
    zone_assignee_id: int | None = None


class LivreurResponse(BaseModel):
    """Driver data returned by the API."""

    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    zone_assignee_id: int | None

    model_config = ConfigDict(from_attributes=True)