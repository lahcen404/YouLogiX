from tests.fixtures import api_client, create_parcel, create_parcel_setup


def test_history_list_lookups_and_detail(api_client):
    setup = create_parcel_setup(api_client)
    parcel = create_parcel(api_client, setup)
    api_client.patch(
        f"/colis/{parcel['id']}",
        json={"statut": "collecté"},
    )

    all_history = api_client.get("/historique")
    parcel_history = api_client.get(
        f"/historique/by-colis/{parcel['id']}"
    )
    driver_history = api_client.get(
        f"/historique/by-livreur/{setup['driver']['id']}"
    )

    assert all_history.status_code == 200
    assert len(all_history.json()) == 2
    assert parcel_history.status_code == 200
    assert len(parcel_history.json()) == 2
    assert driver_history.status_code == 200
    assert len(driver_history.json()) == 2

    history_id = parcel_history.json()[0]["id"]
    detail = api_client.get(f"/historique/{history_id}")
    assert detail.status_code == 200
    assert detail.json()["id_colis"] == parcel["id"]


def test_history_detail_for_unknown_id_returns_not_found(api_client):
    assert api_client.get("/historique/999").status_code == 404