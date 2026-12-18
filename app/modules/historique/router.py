from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.pagination import PaginationParams
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import HistoriqueStatutResponse
from app.modules.historique.service import HistoriqueService

router = APIRouter(prefix="/historique", tags=["Historique"])


def get_historique_service(
    db: Session = Depends(get_db),
) -> HistoriqueService:
    return HistoriqueService(HistoriqueRepository(db))


@router.get("", response_model=list[HistoriqueStatutResponse])
def get_historique_list(
    pagination: PaginationParams = Depends(),
    service: HistoriqueService = Depends(get_historique_service),
) -> list[HistoriqueStatutResponse]:
    return service.get_all_historique(pagination)


@router.get("/by-colis/{colis_id}", response_model=list[HistoriqueStatutResponse])
def get_historique_by_colis(
    colis_id: int = Path(gt=0),
    pagination: PaginationParams = Depends(),
    service: HistoriqueService = Depends(get_historique_service),
) -> list[HistoriqueStatutResponse]:
    return service.get_historique_by_colis(colis_id, pagination)


@router.get(
    "/by-livreur/{livreur_id}",
    response_model=list[HistoriqueStatutResponse],
)
def get_historique_by_livreur(
    livreur_id: int = Path(gt=0),
    pagination: PaginationParams = Depends(),
    service: HistoriqueService = Depends(get_historique_service),
) -> list[HistoriqueStatutResponse]:
    return service.get_historique_by_livreur(livreur_id, pagination)


@router.get("/{historique_id}", response_model=HistoriqueStatutResponse)
def get_historique(
    historique_id: int = Path(gt=0),
    service: HistoriqueService = Depends(get_historique_service),
) -> HistoriqueStatutResponse:
    return service.get_historique(historique_id)