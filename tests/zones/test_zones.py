from tests.fixtures import api_client


def test_zone_crud_and_postal_code_lookup(api_client):
    created = api_client.post(
        "/zones",
        json={"nom": "Central", "code_postal": "10000"},
    )
    assert created.status_code == 201
    zone = created.json()

    assert api_client.get("/zones").json() == [zone]
    assert api_client.get(f"/zones/{zone['id']}").json() == zone
    assert api_client.get(
        f"/zones/code-postal/{zone['code_postal']}"
    ).json() == zone

    updated = api_client.patch(
        f"/zones/{zone['id']}",
        json={"nom": "Central updated"},
    )
    assert updated.status_code == 200
    assert updated.json()["nom"] == "Central updated"

    assert api_client.delete(f"/zones/{zone['id']}").status_code == 204
    assert api_client.get(f"/zones/{zone['id']}").status_code == 404


def test_zone_validation_and_missing_record(api_client):
    assert api_client.post("/zones", json={"nom": "Incomplete"}).status_code == 422
    assert api_client.get("/zones/999").status_code == 404
    assert api_client.get("/zones/code-postal/99999").status_code == 404
    assert api_client.patch(
        "/zones/999",
        json={"nom": "Missing"},
    ).status_code == 404
    assert api_client.delete("/zones/999").status_code == 404