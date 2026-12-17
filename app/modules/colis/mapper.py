"""Mapping functions for parcels."""

from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisResponse


def to_response(colis: Colis) -> ColisResponse:
    """Convert a parcel ORM instance to its response schema."""
    return ColisResponse.model_validate(colis)