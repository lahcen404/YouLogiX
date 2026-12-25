import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.core.dependencies import get_db
from app.core.security import create_access_token
from app.main import app
from app.modules.utilisateurs.models import Utilisateur
from app.utils.enums.user_role import UserRole


def create_parcel_setup(api_client):
    sender = api_client.post(
        "/clients",
        json={
            "nom": "Test",
            "prenom": "Sender",
            "email": "sender@example.test",
            "telephone": "0600000001",
            "adresse": "Rabat",
        },
    )
    recipient = api_client.post(
        "/destinataires",
        json={
            "nom": "Test",
            "prenom": "Recipient",
            "email": "recipient@example.test",
            "telephone": "0600000002",
            "adresse": "Casablanca",
        },
    )
    zone = api_client.post(
        "/zones",
        json={"nom": "Test Zone", "code_postal": "30000"},
    )
    assert sender.status_code == recipient.status_code == zone.status_code == 201

    driver = api_client.post(
        "/livreurs",
        json={
            "nom": "Test",
            "prenom": "Driver",
            "telephone": "0600000003",
            "vehicule": "Van",
            "zone_assignee_id": zone.json()["id"],
        },
    )
    assert driver.status_code == 201

    return {
        "sender": sender.json(),
        "recipient": recipient.json(),
        "zone": zone.json(),
        "driver": driver.json(),
    }


def create_parcel(api_client, setup, **overrides):
    data = {
        "description": "Test parcel",
        "poids": "2.50",
        "ville_destination": "Rabat",
        "id_livreur": setup["driver"]["id"],
        "id_client_expediteur": setup["sender"]["id"],
        "id_destinataire": setup["recipient"]["id"],
        "id_zone": setup["zone"]["id"],
    }
    data.update(overrides)
    response = api_client.post("/colis", json=data)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def api_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)

    with Session(engine) as db:
        manager = Utilisateur(
            email="manager@example.test",
            hashed_password="unused-test-password-hash",
            role=UserRole.MANAGER,
            is_active=True,
        )
        db.add(manager)
        db.commit()
        manager_token = create_access_token(manager.id, manager.role.value)

    def override_get_db():
        with Session(engine, expire_on_commit=False) as db:
            yield db

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(
            app,
            headers={"Authorization": f"Bearer {manager_token}"},
        ) as test_client:
            yield test_client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override
        Base.metadata.drop_all(engine)
        engine.dispose()
