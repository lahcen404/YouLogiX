"""Mapping functions for recipients."""

from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireResponse


def to_response(destinataire: Destinataire) -> DestinataireResponse:
    """Convert a recipient ORM instance to its response schema."""
    return DestinataireResponse.model_validate(destinataire)