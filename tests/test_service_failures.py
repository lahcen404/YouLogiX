from unittest.mock import Mock

import pytest
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import ConflictException
from app.modules.clients.schemas import ClientCreate
from app.modules.clients.service import ClientService
from app.modules.destinataires.schemas import DestinataireCreate
from app.modules.destinataires.service import DestinataireService
from app.modules.historique.schemas import HistoriqueStatutCreate
from app.modules.historique.service import HistoriqueService
from app.modules.livreurs.schemas import LivreurCreate
from app.modules.livreurs.service import LivreurService
from app.modules.zones.schemas import ZoneCreate
from app.modules.zones.service import ZoneService
from app.utils.enums import ParcelStatus


@pytest.mark.parametrize(
    ("service_type", "method_name", "data"),
    [
        (
            ClientService,
            "create_client",
            ClientCreate(
                nom="Test",
                prenom="Client",
                email="client@example.test",
                telephone="0600000000",
                adresse="Rabat",
            ),
        ),
        (
            DestinataireService,
            "create_destinataire",
            DestinataireCreate(
                nom="Test",
                prenom="Recipient",
                email="recipient@example.test",
                telephone="0600000001",
                adresse="Fes",
            ),
        ),
        (
            LivreurService,
            "create_livreur",
            LivreurCreate(
                nom="Test",
                prenom="Driver",
                telephone="0600000002",
                vehicule="Van",
            ),
        ),
        (
            ZoneService,
            "create_zone",
            ZoneCreate(nom="Test zone", code_postal="10000"),
        ),
        (
            HistoriqueService,
            "create_historique",
            HistoriqueStatutCreate(
                id_colis=1,
                ancien_statut=None,
                nouveau_statut=ParcelStatus.CREATED,
            ),
        ),
    ],
)
@pytest.mark.parametrize(
    ("database_error", "expected_error"),
    [
        (
            IntegrityError("insert", {}, Exception("constraint violation")),
            ConflictException,
        ),
        (SQLAlchemyError("database unavailable"), SQLAlchemyError),
    ],
)
def test_create_rolls_back_on_database_errors(
    service_type,
    method_name,
    data,
    database_error,
    expected_error,
):
    repository = Mock()
    repository.db.commit.side_effect = database_error

    if service_type is ClientService:
        repository.get_by_email.return_value = None
        service = service_type(repository)
    elif service_type is HistoriqueService:
        related_repositories = [Mock(db=repository.db) for _ in range(3)]
        service = service_type(repository, *related_repositories)
    else:
        service = service_type(repository)

    with pytest.raises(expected_error):
        getattr(service, method_name)(data)

    repository.db.rollback.assert_called_once_with()
