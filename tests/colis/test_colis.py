from tests.fixtures import api_client, create_parcel, create_parcel_setup


def test_create_list_filter_and_read_parcels(api_client):
    setup = create_parcel_setup(api_client)
    parcel = create_parcel(api_client, setup, priorite="high")

    assert parcel["statut"] == "créé"
    assert api_client.get("/colis").json() == [parcel]
    assert api_client.get(
        f"/colis?zone_id={setup['zone']['id']}"
    ).json() == [parcel]
    assert api_client.get(
        f"/colis?livreur_id={setup['driver']['id']}"
    ).json() == [parcel]
    assert api_client.get(
        "/colis?ville_destination=Rabat&priorite=high"
    ).json() == [parcel]
    assert api_client.get(f"/colis/{parcel['id']}").json() == parcel


def test_update_parcel_details_and_preserve_history(api_client):
    setup = create_parcel_setup(api_client)
    parcel = create_parcel(api_client, setup)

    response = api_client.patch(
        f"/colis/{parcel['id']}",
        json={"description": "Updated parcel"},
    )
    assert response.status_code == 200
    assert response.json()["description"] == "Updated parcel"
    assert api_client.delete(f"/colis/{parcel['id']}").status_code == 409


def test_parcel_validation_and_missing_record(api_client):
    assert api_client.post(
        "/colis",
        json={"description": "Incomplete"},
    ).status_code == 422
    assert api_client.get("/colis/999").status_code == 404
    assert api_client.patch(
        "/colis/999",
        json={"description": "Missing"},
    ).status_code == 404
    assert api_client.delete("/colis/999").status_code == 404