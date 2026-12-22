from tests.fixtures import api_client


def recipient_data(email="recipient@example.test"):
    return {
        "nom": "Test",
        "prenom": "Recipient",
        "email": email,
        "telephone": "0600000001",
        "adresse": "Rabat",
    }


def test_recipient_crud_routes(api_client):
    created = api_client.post(
        "/destinataires",
        json=recipient_data(),
    )
    assert created.status_code == 201
    recipient = created.json()

    assert api_client.get("/destinataires").json() == [recipient]
    assert api_client.get(
        f"/destinataires/{recipient['id']}"
    ).json() == recipient

    updated = api_client.patch(
        f"/destinataires/{recipient['id']}",
        json={"adresse": "Casablanca"},
    )
    assert updated.status_code == 200
    assert updated.json()["adresse"] == "Casablanca"

    assert api_client.delete(
        f"/destinataires/{recipient['id']}"
    ).status_code == 204
    assert api_client.get(
        f"/destinataires/{recipient['id']}"
    ).status_code == 404


def test_recipient_validation_and_missing_record(api_client):
    assert api_client.post(
        "/destinataires",
        json={"nom": "Incomplete"},
    ).status_code == 422
    assert api_client.get("/destinataires/999").status_code == 404
    assert api_client.patch(
        "/destinataires/999",
        json={"nom": "Missing"},
    ).status_code == 404
    assert api_client.delete("/destinataires/999").status_code == 404