
from collections.abc import Generator

from fastapi import Depends, HTTPException, status
from jose import JWTError
from sqlalchemy.orm import Session
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.database import SessionLocal
from app.core.security import decode_access_token
from app.modules.chatbot.service import ChatbotService
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.utils.enums.user_role import UserRole
from app.modules.clients.repository import ClientRepository
from app.modules.utilisateurs.service import UtilisateurService
from app.modules.livreurs.repository import LivreurRepository

bearer_scheme = HTTPBearer(auto_error=False)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_chatbot_service() -> ChatbotService:
    return ChatbotService()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Utilisateur:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        user_id = int(user_id)
        if user_id <= 0:
            raise credentials_exception

    except (JWTError, ValueError, TypeError):
        raise credentials_exception

    repository = UtilisateurRepository(db)
    user = repository.get_by_id(user_id)

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise credentials_exception

    return user



def require_roles(*allowed_roles: UserRole):
    def role_checker(
        current_user: Utilisateur = Depends(get_current_user),
    ) -> Utilisateur:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this resource",
            )

        return current_user

    return role_checker


def get_utilisateur_service(
    db: Session = Depends(get_db),
) -> UtilisateurService:
    user_repository = UtilisateurRepository(db)
    client_repository = ClientRepository(db)
    livreur_repository = LivreurRepository(db)

    return UtilisateurService(
        user_repository=user_repository,
        client_repository=client_repository,
        livreur_repository=livreur_repository,
    )