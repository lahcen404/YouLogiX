from tests.fixtures import api_client


def test_driver_crud_and_zone_filter(api_client):
    zone = api_client.post(
        "/zones",
        json={"nom": "North", "code_postal": "30000"},
    ).json()
    driver_data = {
        "nom": "Test",
        "prenom": "Driver",
        "telephone": "0600000001",
        "vehicule": "Van",
        "zone_assignee_id": zone["id"],
    }

    created = api_client.post("/livreurs", json=driver_data)
    assert created.status_code == 201
    driver = created.json()

    assert api_client.get("/livreurs").json() == [driver]
    assert api_client.get(
        f"/livreurs?zone_id={zone['id']}"
    ).json() == [driver]
    assert api_client.get(f"/livreurs/{driver['id']}").json() == driver

    updated = api_client.patch(
        f"/livreurs/{driver['id']}",
        json={"zone_assignee_id": None},
    )
    assert updated.status_code == 200
    assert updated.json()["zone_assignee_id"] is None

    assert api_client.delete(f"/livreurs/{driver['id']}").status_code == 204
    assert api_client.get(f"/livreurs/{driver['id']}").status_code == 404


def test_driver_validation_and_missing_record(api_client):
    assert api_client.post(
        "/livreurs",
        json={"nom": "Incomplete"},
    ).status_code == 422
    assert api_client.post(
        "/livreurs",
        json={
            "nom": "Test",
            "prenom": "Driver",
            "telephone": "0600000001",
            "vehicule": "Van",
            "zone_assignee_id": 999,
        },
    ).status_code == 409
    assert api_client.get("/livreurs/999").status_code == 404
    assert api_client.patch(
        "/livreurs/999",
        json={"nom": "Missing"},
    ).status_code == 404
    assert api_client.delete("/livreurs/999").status_code == 404