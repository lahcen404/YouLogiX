"""Mapping functions for parcel status history."""

from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.schemas import HistoriqueStatutResponse


def to_response(historique: HistoriqueStatut) -> HistoriqueStatutResponse:
    """Convert a history ORM instance to its response schema."""
    return HistoriqueStatutResponse.model_validate(historique)