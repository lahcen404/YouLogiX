import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.core.dependencies import get_db
from app.main import app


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

    def override_get_db():
        with Session(engine, expire_on_commit=False) as db:
            yield db

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override
        Base.metadata.drop_all(engine)
        engine.dispose()


def client_data(email="client@example.test"):
    return {
        "nom": "Test",
        "prenom": "Client",
        "email": email,
        "telephone": "0600000000",
        "adresse": "Rabat",
    }


def test_create_and_read_client(api_client):
    response = api_client.post("/clients", json=client_data())

    assert response.status_code == 201
    client = response.json()
    assert client["nom"] == "Test"
    assert client["email"] == "client@example.test"

    assert api_client.get("/clients").json() == [client]
    assert api_client.get(f"/clients/{client['id']}").json() == client
    assert api_client.get(
        f"/clients/by-email/{client['email']}"
    ).json() == client


def test_duplicate_client_email_returns_conflict(api_client):
    assert api_client.post("/clients", json=client_data()).status_code == 201

    response = api_client.post("/clients", json=client_data())

    assert response.status_code == 409
    assert response.json()["detail"] == "A client with this email already exists"


def test_update_client_and_reject_duplicate_email(api_client):
    first = api_client.post(
        "/clients",
        json=client_data("first@example.test"),
    ).json()
    second = api_client.post(
        "/clients",
        json=client_data("second@example.test"),
    ).json()

    updated = api_client.patch(
        f"/clients/{first['id']}",
        json={"nom": "Updated"},
    )
    assert updated.status_code == 200
    assert updated.json()["nom"] == "Updated"

    duplicate_email = api_client.patch(
        f"/clients/{first['id']}",
        json={"email": second["email"]},
    )
    assert duplicate_email.status_code == 409

    null_name = api_client.patch(
        f"/clients/{first['id']}",
        json={"nom": None},
    )
    assert null_name.status_code == 400


def test_client_lookup_and_update_for_missing_id_return_not_found(api_client):
    assert api_client.get("/clients/999").status_code == 404
    assert api_client.patch("/clients/999", json={"nom": "Missing"}).status_code == 404
    assert api_client.get(
        "/clients/by-email/missing@example.test"
    ).status_code == 404


def test_delete_client(api_client):
    client = api_client.post("/clients", json=client_data()).json()

    response = api_client.delete(f"/clients/{client['id']}")

    assert response.status_code == 204
    assert api_client.get(f"/clients/{client['id']}").status_code == 404


def test_client_request_validation(api_client):
    missing_fields = api_client.post("/clients", json={"nom": "Incomplete"})
    assert missing_fields.status_code == 422

    invalid_id = api_client.get("/clients/0")
    assert invalid_id.status_code == 422