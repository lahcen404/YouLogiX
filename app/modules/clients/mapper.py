"""Mapping functions for clients."""

from app.modules.clients.models import Client
from app.modules.clients.schemas import ClientResponse


def to_response(client: Client) -> ClientResponse:
    """Convert a client ORM instance to its response schema."""
    return ClientResponse.model_validate(client)