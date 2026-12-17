"""Mapping functions for delivery zones."""

from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneResponse


def to_response(zone: Zone) -> ZoneResponse:
    """Convert a zone ORM instance to its response schema."""
    return ZoneResponse.model_validate(zone)