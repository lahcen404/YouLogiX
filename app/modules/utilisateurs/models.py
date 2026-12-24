
"""User database model for authentication."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.utils.enums.user_role import UserRole

if TYPE_CHECKING:
    from app.modules.clients.models import Client
    from app.modules.livreurs.models import Livreur


class Utilisateur(Base):
    """An application user account."""

    __tablename__ = "utilisateurs"

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    client: Mapped["Client | None"] = relationship(
        back_populates="utilisateur",
        uselist=False,
    )

    livreur: Mapped["Livreur | None"] = relationship(
        back_populates="utilisateur",
        uselist=False,
    )
