
"""Authentication application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import ConflictException
from app.core.security import hash_password, verify_password, create_access_token
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import SenderRegisterRequest, UtilisateurResponse
from app.utils.enums.user_role import UserRole

from app.core.exceptions import UnauthorizedException
from app.modules.utilisateurs.schemas import TokenResponse, LoginRequest

logger = logging.getLogger(__name__)


class UtilisateurService:
    """Handle user registration and authentication."""

    def __init__(
        self,
        user_repository: UtilisateurRepository,
        client_repository: ClientRepository,
    ) -> None:
        self.user_repository = user_repository
        self.client_repository = client_repository

    def register_sender(
        self,
        user_data: SenderRegisterRequest,
    ) -> UtilisateurResponse:

        if self.user_repository.get_by_email(user_data.email) is not None:
            raise ConflictException("An account with this email already exists")

        if self.client_repository.get_by_email(user_data.email) is not None:
            raise ConflictException("A client with this email already exists")

        try:
            user = Utilisateur(
                email=user_data.email,
                hashed_password=hash_password(user_data.password),
                role=UserRole.SENDER,
            )

            self.user_repository.create(user)

            client = Client(
                nom=user_data.nom,
                prenom=user_data.prenom,
                email=user_data.email,
                telephone=user_data.telephone,
                adresse=user_data.adresse,
                utilisateur=user,
            )

            self.client_repository.create(client)

            self.user_repository.db.commit()

        except IntegrityError as exc:
            self.user_repository.db.rollback()
            raise ConflictException(
                "An account or client with this email already exists"
            ) from exc

        except SQLAlchemyError:
            self.user_repository.db.rollback()
            raise

        logger.info("Sender registered: user_id=%s", user.id)

        return UtilisateurResponse.model_validate(user)



    def authenticate_user(self, credentials: LoginRequest) -> TokenResponse:
        user = self.user_repository.get_by_email(credentials.email)

        if (
            user is None
            or not user.is_active
            or not verify_password(credentials.password, user.hashed_password)
        ):
            raise UnauthorizedException()

        access_token = create_access_token(
            user_id=user.id,
            role=user.role.value,
        )

        return TokenResponse(access_token=access_token)