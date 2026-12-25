from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.core.pagination import PaginationParams
from app.modules.clients.repository import ClientRepository
from app.modules.colis.repository import ColisRepository
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import HistoriqueStatutResponse
from app.modules.historique.service import HistoriqueService
from app.modules.livreurs.repository import LivreurRepository
from app.modules.utilisateurs.models import Utilisateur
from app.utils.enums.user_role import UserRole

router = APIRouter(prefix="/historique", tags=["Historique"])


def get_historique_service(
    db: Session = Depends(get_db),
) -> HistoriqueService:
    return HistoriqueService(
        HistoriqueRepository(db),
        ColisRepository(db),
        ClientRepository(db),
        LivreurRepository(db),
    )


@router.get("", response_model=list[HistoriqueStatutResponse])
def get_historique_list(
    pagination: PaginationParams = Depends(),
    current_user: Utilisateur = Depends(require_roles(UserRole.MANAGER)),
    service: HistoriqueService = Depends(get_historique_service),
) -> list[HistoriqueStatutResponse]:
    return service.get_all_historique(pagination, current_user)


@router.get("/by-colis/{colis_id}", response_model=list[HistoriqueStatutResponse])
def get_historique_by_colis(
    colis_id: int = Path(gt=0),
    pagination: PaginationParams = Depends(),
    current_user: Utilisateur = Depends(
        require_roles(UserRole.MANAGER, UserRole.DRIVER, UserRole.SENDER)
    ),
    service: HistoriqueService = Depends(get_historique_service),
) -> list[HistoriqueStatutResponse]:
    return service.get_historique_by_colis(colis_id, pagination, current_user)


@router.get(
    "/by-livreur/{livreur_id}",
    response_model=list[HistoriqueStatutResponse],
)
def get_historique_by_livreur(
    livreur_id: int = Path(gt=0),
    pagination: PaginationParams = Depends(),
    current_user: Utilisateur = Depends(
        require_roles(UserRole.MANAGER, UserRole.DRIVER)
    ),
    service: HistoriqueService = Depends(get_historique_service),
) -> list[HistoriqueStatutResponse]:
    return service.get_historique_by_livreur(
        livreur_id,
        pagination,
        current_user,
    )


@router.get("/{historique_id}", response_model=HistoriqueStatutResponse)
def get_historique(
    historique_id: int = Path(gt=0),
    current_user: Utilisateur = Depends(
        require_roles(UserRole.MANAGER, UserRole.DRIVER, UserRole.SENDER)
    ),
    service: HistoriqueService = Depends(get_historique_service),
) -> HistoriqueStatutResponse:
    return service.get_historique(historique_id, current_user)