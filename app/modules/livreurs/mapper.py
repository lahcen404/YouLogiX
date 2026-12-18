"""Mapping functions for delivery drivers."""

from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurResponse


def to_response(livreur: Livreur) -> LivreurResponse:
    """Convert a driver ORM instance to its response schema."""
    return LivreurResponse.model_validate(livreur)