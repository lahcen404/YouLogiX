"""Pydantic schemas for delivery drivers."""

from pydantic import BaseModel, ConfigDict, Field


class LivreurCreate(BaseModel):
    """Data required to create a driver."""

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    zone_assignee_id: int | None = Field(default=None, gt=0)


class LivreurUpdate(BaseModel):
    """Data allowed when updating a driver."""

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    vehicule: str | None = Field(default=None, min_length=1, max_length=100)
    zone_assignee_id: int | None = Field(default=None, gt=0)


class LivreurResponse(BaseModel):
    """Driver data returned by the API."""

    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    zone_assignee_id: int | None

    model_config = ConfigDict(from_attributes=True)