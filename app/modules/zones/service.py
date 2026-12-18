"""Delivery zone application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.core.pagination import PaginationParams
from app.modules.zones.mapper import to_response
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate

logger = logging.getLogger(__name__)


class ZoneService:
    """Create, read, update, and delete delivery zones."""

    def __init__(self, repository: ZoneRepository) -> None:
        self.repository = repository

    def create_zone(self, zone_data: ZoneCreate) -> ZoneResponse:
        zone = Zone(**zone_data.model_dump())
        try:
            self.repository.create(zone)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException("Zone conflicts with existing data") from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Zone created: id=%s", zone.id)
        return to_response(zone)

    def get_zone(self, zone_id: int) -> ZoneResponse:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException("Zone not found")
        return to_response(zone)

    def get_zone_by_code_postal(self, code_postal: str) -> ZoneResponse:
        zone = self.repository.get_by_code_postal(code_postal)
        if zone is None:
            raise NotFoundException("Zone not found")
        return to_response(zone)

    def get_all_zones(
        self,
        pagination: PaginationParams,
        sort_by: str = "id",
    ) -> list[ZoneResponse]:
        try:
            rows = self.repository.get_all(
                skip=pagination.offset,
                limit=pagination.page_size,
                sort_by=sort_by,
                sort_order=pagination.sort_order,
            )
        except ValueError as exc:
            raise BadRequestException(str(exc)) from exc
        return [to_response(row) for row in rows]

    def update_zone(
        self,
        zone_id: int,
        zone_data: ZoneUpdate,
    ) -> ZoneResponse:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException("Zone not found")

        updates = zone_data.model_dump(exclude_unset=True)
        if not updates:
            return to_response(zone)
        for field, value in updates.items():
            if value is None:
                raise BadRequestException(f"{field} cannot be null")
            setattr(zone, field, value)

        try:
            self.repository.update(zone)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Zone update conflicts with existing data"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Zone updated: id=%s", zone_id)
        return to_response(zone)

    def delete_zone(self, zone_id: int) -> None:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException("Zone not found")
        if self.repository.has_drivers_or_parcels(zone_id):
            raise ConflictException(
                "Zone is referenced by existing drivers or parcels"
            )

        try:
            self.repository.delete(zone)
            self.repository.db.commit()
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise ConflictException(
                "Zone is referenced by existing drivers or parcels"
            ) from exc
        except SQLAlchemyError:
            self.repository.db.rollback()
            raise

        logger.info("Zone deleted: id=%s", zone_id)