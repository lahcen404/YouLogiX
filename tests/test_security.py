from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from tests.fixtures import api_client, create_parcel_setup


def register_sender(api_client, email):
    registration = api_client.post(
        "/auth/register",
        json={
            "nom": "Test",
            "prenom": "Sender",
            "email": email,
            "password": "test-password-123",
            "telephone": "0600000001",
            "adresse": "Rabat",
        },
    )
    assert registration.status_code == 201, registration.text

    login = api_client.post(
        "/auth/login",
        json={"email": email, "password": "test-password-123"},
    )
    assert login.status_code == 200, login.text
    return login.json()["access_token"]


def login_driver(api_client, email):
    response = api_client.post(
        "/auth/login",
        json={"email": email, "password": "driver-password-123"},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def create_driver_account(api_client, email):
    response = api_client.post(
        "/auth/drivers",
        json={
            "nom": "Test",
            "prenom": "Driver",
            "email": email,
            "password": "driver-password-123",
            "telephone": "0600000002",
            "vehicule": "Van",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def set_token(api_client, token):
    api_client.headers["Authorization"] = f"Bearer {token}"


def test_password_hashing_and_verification():
    hashed_password = hash_password("correct-password")

    assert hashed_password != "correct-password"
    assert verify_password("correct-password", hashed_password)
    assert not verify_password("wrong-password", hashed_password)


def test_jwt_creation_and_decoding():
    token = create_access_token(42, "sender")

    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == "sender"
    assert "exp" in payload


def test_jwt_rejects_expired_and_modified_tokens():
    expired_token = jwt.encode(
        {
            "sub": "1",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    valid_token = create_access_token(1, "manager")
    header, payload, signature = valid_token.split(".")
    changed_signature = ("a" if signature[0] != "a" else "b") + signature[1:]
    modified_token = f"{header}.{payload}.{changed_signature}"

    for token in (expired_token, modified_token):
        try:
            decode_access_token(token)
        except JWTError:
            continue
        raise AssertionError("Invalid JWT was accepted")


def test_login_registration_and_sender_role(api_client):
    email = "security.sender@example.test"
    registration = api_client.post(
        "/auth/register",
        json={
            "nom": "Test",
            "prenom": "Sender",
            "email": email,
            "password": "sender-password-123",
            "telephone": "0600000003",
            "adresse": "Casa",
            "role": "manager",
        },
    )
    assert registration.status_code == 201
    assert registration.json()["role"] == "sender"

    login = api_client.post(
        "/auth/login",
        json={"email": email, "password": "sender-password-123"},
    )
    assert login.status_code == 200
    set_token(api_client, login.json()["access_token"])
    assert api_client.get("/auth/me").json()["role"] == "sender"

    assert api_client.post(
        "/auth/register",
        json={
            "nom": "Test",
            "prenom": "Sender",
            "email": email,
            "password": "sender-password-123",
            "telephone": "0600000003",
            "adresse": "Casa",
        },
    ).status_code == 409


def test_login_rejects_incorrect_credentials(api_client):
    email = "login.sender@example.test"
    register_sender(api_client, email)

    response = api_client.post(
        "/auth/login",
        json={"email": email, "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_missing_and_invalid_authentication_return_401(api_client):
    api_client.headers.pop("Authorization", None)
    assert api_client.get("/auth/me").status_code == 401
    assert api_client.get("/clients").status_code == 401

    api_client.headers["Authorization"] = "Bearer invalid-token"
    assert api_client.get("/auth/me").status_code == 401
    assert api_client.get("/clients").status_code == 401


def test_jwt_without_subject_or_with_unknown_user_returns_401(api_client):
    token_without_subject = jwt.encode(
        {
            "role": "manager",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    unknown_user_token = create_access_token(999999, "sender")

    for token in (token_without_subject, unknown_user_token):
        set_token(api_client, token)
        assert api_client.get("/auth/me").status_code == 401


def test_inactive_driver_cannot_login_or_use_existing_token(api_client):
    driver = create_driver_account(api_client, "inactive.driver@example.test")
    token = login_driver(api_client, "inactive.driver@example.test")

    deactivated = api_client.patch(
        f"/auth/drivers/{driver['livreur_id']}/active",
        json={"is_active": False},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    assert api_client.post(
        "/auth/login",
        json={
            "email": "inactive.driver@example.test",
            "password": "driver-password-123",
        },
    ).status_code == 401

    set_token(api_client, token)
    assert api_client.get("/auth/me").status_code == 401


def test_manager_only_routes_reject_sender(api_client):
    token = register_sender(api_client, "role.sender@example.test")
    set_token(api_client, token)

    assert api_client.get("/clients").status_code == 403
    assert api_client.post(
        "/destinataires",
        json={
            "nom": "Test",
            "prenom": "Recipient",
            "email": "recipient.role@example.test",
            "telephone": "0600000004",
            "adresse": "Fes",
        },
    ).status_code == 403
    assert api_client.get("/livreurs").status_code == 403
    assert api_client.get("/historique").status_code == 403


def test_sender_can_only_create_and_read_own_parcels(api_client):
    recipient = api_client.post(
        "/destinataires",
        json={
            "nom": "Test",
            "prenom": "Recipient",
            "email": "ownership.recipient@example.test",
            "telephone": "0600000005",
            "adresse": "Fes",
        },
    ).json()
    zone = api_client.post(
        "/zones",
        json={"nom": "Ownership", "code_postal": "70000"},
    ).json()

    sender_one_token = register_sender(
        api_client,
        "owner.one@example.test",
    )
    set_token(api_client, sender_one_token)
    parcel_one = api_client.post(
        "/colis",
        json={
            "description": "Sender one's parcel",
            "poids": "1.25",
            "ville_destination": "Rabat",
            "id_destinataire": recipient["id"],
            "id_zone": zone["id"],
        },
    )
    assert parcel_one.status_code == 201, parcel_one.text
    parcel_one_id = parcel_one.json()["id"]
    assert [item["id"] for item in api_client.get("/colis").json()] == [
        parcel_one_id
    ]

    sender_two_token = register_sender(
        api_client,
        "owner.two@example.test",
    )
    set_token(api_client, sender_two_token)
    parcel_two = api_client.post(
        "/colis",
        json={
            "description": "Sender two's parcel",
            "poids": "2.25",
            "ville_destination": "Casa",
            "id_destinataire": recipient["id"],
            "id_zone": zone["id"],
        },
    )
    assert parcel_two.status_code == 201, parcel_two.text

    assert api_client.get("/colis").json()[0]["id"] == parcel_two.json()["id"]
    assert api_client.get(f"/colis/{parcel_one_id}").status_code == 403
    assert api_client.get(
        f"/historique/by-colis/{parcel_one_id}"
    ).status_code == 403

    set_token(api_client, sender_one_token)
    assert api_client.get(f"/colis/{parcel_one_id}").status_code == 200
    assert api_client.get(
        f"/historique/by-colis/{parcel_one_id}"
    ).status_code == 200
    assert api_client.patch(
        f"/colis/{parcel_one_id}",
        json={"statut": "collecté"},
    ).status_code == 403


def test_driver_can_only_view_assigned_parcels_and_change_status(api_client):
    setup = api_client  # The fixture authenticates requests as the manager.
    zone = setup.post(
        "/zones",
        json={"nom": "Driver access", "code_postal": "80000"},
    ).json()
    recipient = setup.post(
        "/destinataires",
        json={
            "nom": "Test",
            "prenom": "Recipient",
            "email": "driver.access.recipient@example.test",
            "telephone": "0600000006",
            "adresse": "Rabat",
        },
    ).json()
    sender = setup.post(
        "/clients",
        json={
            "nom": "Test",
            "prenom": "Sender",
            "email": "driver.access.sender@example.test",
            "telephone": "0600000007",
            "adresse": "Casa",
        },
    ).json()
    first_driver = create_driver_account(
        api_client,
        "driver.one@example.test",
    )
    second_driver = create_driver_account(
        api_client,
        "driver.two@example.test",
    )
    parcel_data = {
        "description": "Assigned parcel",
        "poids": "1.00",
        "ville_destination": "Rabat",
        "id_client_expediteur": sender["id"],
        "id_destinataire": recipient["id"],
        "id_zone": zone["id"],
    }
    first_parcel = setup.post(
        "/colis",
        json={**parcel_data, "id_livreur": first_driver["livreur_id"]},
    ).json()
    second_parcel = setup.post(
        "/colis",
        json={**parcel_data, "id_livreur": second_driver["livreur_id"]},
    ).json()

    first_driver_token = login_driver(api_client, "driver.one@example.test")
    set_token(api_client, first_driver_token)
    assert [row["id"] for row in api_client.get("/colis").json()] == [
        first_parcel["id"]
    ]
    assert api_client.get(f"/colis/{second_parcel['id']}").status_code == 403
    assert api_client.patch(
        f"/colis/{second_parcel['id']}",
        json={"statut": "collecté"},
    ).status_code == 403
    assert api_client.patch(
        f"/colis/{first_parcel['id']}",
        json={"description": "Unauthorized edit"},
    ).status_code == 403
    assert api_client.patch(
        f"/colis/{first_parcel['id']}",
        json={"statut": "collecté"},
    ).status_code == 200
    assert api_client.get(
        f"/historique/by-colis/{first_parcel['id']}"
    ).status_code == 200
    assert api_client.get(
        f"/historique/by-colis/{second_parcel['id']}"
    ).status_code == 403
    assert api_client.get(
        f"/historique/by-livreur/{second_driver['livreur_id']}"
    ).status_code == 403
    assert api_client.get("/livreurs").status_code == 403


def test_public_tracking_returns_only_safe_fields(api_client):
    setup = create_parcel_setup(api_client)
    parcel = api_client.post(
        "/colis",
        json={
            "description": "Private parcel details",
            "poids": "3.00",
            "ville_destination": "Marrakech",
            "id_livreur": None,
            "id_client_expediteur": setup["sender"]["id"],
            "id_destinataire": setup["recipient"]["id"],
            "id_zone": setup["zone"]["id"],
        },
    )
    assert parcel.status_code == 201, parcel.text

    api_client.headers.pop("Authorization", None)
    response = api_client.get(
        f"/public/colis/{parcel.json()['id']}/statut"
    )

    assert response.status_code == 200
    assert set(response.json()) == {
        "statut",
        "last_status_update",
        "ville_destination",
    }
    assert response.json()["statut"] == "créé"
    assert response.json()["ville_destination"] == "Marrakech"
    assert response.json()["last_status_update"] is not None
