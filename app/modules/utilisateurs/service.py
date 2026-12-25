
"""Authentication application services."""

import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import ConflictException, NotFoundException
from app.core.security import hash_password, verify_password, create_access_token
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import (
    DriverAccountCreate,
    DriverAccountResponse,
    SenderRegisterRequest,
    UserActiveUpdate,
    UtilisateurResponse,
)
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
        livreur_repository: LivreurRepository,
    ) -> None:
        self.user_repository = user_repository
        self.client_repository = client_repository
        self.livreur_repository = livreur_repository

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

    def create_driver_account(
        self,
        user_data: DriverAccountCreate,
    ) -> DriverAccountResponse:
        if self.user_repository.get_by_email(user_data.email) is not None:
            raise ConflictException("An account with this email already exists")

        if self.client_repository.get_by_email(user_data.email) is not None:
            raise ConflictException("A client with this email already exists")

        try:
            user = Utilisateur(
                email=user_data.email,
                hashed_password=hash_password(user_data.password),
                role=UserRole.DRIVER,
            )
            self.user_repository.create(user)
            driver = self.livreur_repository.create(
                Livreur(
                    nom=user_data.nom,
                    prenom=user_data.prenom,
                    telephone=user_data.telephone,
                    vehicule=user_data.vehicule,
                    zone_assignee_id=user_data.zone_assignee_id,
                    utilisateur=user,
                )
            )
            self.user_repository.db.commit()
        except IntegrityError as exc:
            self.user_repository.db.rollback()
            raise ConflictException(
                "Driver account conflicts with existing data"
            ) from exc
        except SQLAlchemyError:
            self.user_repository.db.rollback()
            raise

        logger.info("Driver account created: user_id=%s", user.id)
        response = UtilisateurResponse.model_validate(user).model_dump()
        response["livreur_id"] = driver.id
        return DriverAccountResponse.model_validate(response)

    def update_driver_account_status(
        self,
        driver_id: int,
        update_data: UserActiveUpdate,
    ) -> DriverAccountResponse:
        driver = self.livreur_repository.get_by_id(driver_id)
        if driver is None or driver.utilisateur is None:
            raise NotFoundException("Driver account not found")

        driver.utilisateur.is_active = update_data.is_active
        try:
            self.user_repository.update(driver.utilisateur)
            self.user_repository.db.commit()
        except SQLAlchemyError:
            self.user_repository.db.rollback()
            raise

        logger.info(
            "Driver account status updated: driver_id=%s active=%s",
            driver_id,
            update_data.is_active,
        )
        response = UtilisateurResponse.model_validate(
            driver.utilisateur
        ).model_dump()
        response["livreur_id"] = driver.id
        return DriverAccountResponse.model_validate(response)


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