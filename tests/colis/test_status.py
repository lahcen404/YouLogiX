from tests.fixtures import api_client, create_parcel, create_parcel_setup


def test_status_changes_create_history(api_client):
    setup = create_parcel_setup(api_client)
    parcel = create_parcel(api_client, setup)

    for next_status in ("collecté", "en stock", "en transit", "livré"):
        response = api_client.patch(
            f"/colis/{parcel['id']}",
            json={"statut": next_status},
        )
        assert response.status_code == 200
        assert response.json()["statut"] == next_status

    history = api_client.get(
        f"/historique/by-colis/{parcel['id']}?sort_order=asc"
    ).json()
    assert [entry["nouveau_statut"] for entry in history] == [
        "créé",
        "collecté",
        "en stock",
        "en transit",
        "livré",
    ]


def test_invalid_status_change_is_rejected_without_history(api_client):
    setup = create_parcel_setup(api_client)
    parcel = create_parcel(api_client, setup)

    response = api_client.patch(
        f"/colis/{parcel['id']}",
        json={"statut": "livré"},
    )
    assert response.status_code == 400
    assert len(
        api_client.get(f"/historique/by-colis/{parcel['id']}").json()
    ) == 1