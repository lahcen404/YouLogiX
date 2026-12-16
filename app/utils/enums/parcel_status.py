
from enum import Enum


class ParcelStatus(str, Enum):
    CREATED = "créé"
    COLLECTED = "collecté"
    IN_STOCK = "en stock"
    IN_TRANSIT = "en transit"
    DELIVERED = "livré"
