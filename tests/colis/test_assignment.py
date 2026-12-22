from tests.fixtures import api_client, create_parcel, create_parcel_setup


def test_assign_and_unassign_driver(api_client):
    setup = create_parcel_setup(api_client)
    parcel = create_parcel(api_client, setup, id_livreur=None)
    driver_id = setup["driver"]["id"]

    assigned = api_client.patch(
        f"/colis/{parcel['id']}",
        json={"id_livreur": driver_id},
    )
    assert assigned.status_code == 200
    assert assigned.json()["id_livreur"] == driver_id
    assert len(api_client.get(f"/colis?livreur_id={driver_id}").json()) == 1

    unassigned = api_client.patch(
        f"/colis/{parcel['id']}",
        json={"id_livreur": None},
    )
    assert unassigned.status_code == 200
    assert unassigned.json()["id_livreur"] is None
    assert api_client.get(f"/colis?livreur_id={driver_id}").json() == []


def test_assigning_unknown_driver_returns_conflict(api_client):
    setup = create_parcel_setup(api_client)
    parcel = create_parcel(api_client, setup, id_livreur=None)

    response = api_client.patch(
        f"/colis/{parcel['id']}",
        json={"id_livreur": 999},
    )
    assert response.status_code == 409