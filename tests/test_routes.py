from tests.fixtures import api_client


def test_app_pages_and_openapi(api_client):
    assert api_client.get("/").status_code == 200
    assert api_client.get("/health").status_code == 200
    assert api_client.get("/test-error").status_code == 404
    assert api_client.get("/docs").status_code == 200
    assert api_client.get("/redoc").status_code == 200
    assert api_client.get("/unknown").status_code == 404

    response = api_client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    expected_methods = {
        "/clients": {"get", "post"},
        "/clients/by-email/{email}": {"get"},
        "/clients/{client_id}": {"get", "patch", "delete"},
        "/destinataires": {"get", "post"},
        "/destinataires/{destinataire_id}": {"get", "patch", "delete"},
        "/livreurs": {"get", "post"},
        "/livreurs/{livreur_id}": {"get", "patch", "delete"},
        "/zones": {"get", "post"},
        "/zones/code-postal/{code_postal}": {"get"},
        "/zones/{zone_id}": {"get", "patch", "delete"},
        "/colis": {"get", "post"},
        "/colis/{colis_id}": {"get", "patch", "delete"},
        "/public/colis/{colis_id}/statut": {"get"},
        "/historique": {"get"},
        "/historique/by-colis/{colis_id}": {"get"},
        "/historique/by-livreur/{livreur_id}": {"get"},
        "/historique/{historique_id}": {"get"},
        "/auth/register": {"post"},
        "/auth/login": {"post"},
        "/auth/me": {"get"},
        "/auth/drivers": {"post"},
        "/auth/drivers/{driver_id}/active": {"patch"},
    }

    for path, methods in expected_methods.items():
        assert path in paths
        assert methods == {
            method
            for method in paths[path]
            if method in {"get", "post", "patch", "delete"}
        }


def test_client_routes(api_client):
    client_data = {
        "nom": "Test",
        "prenom": "Sender",
        "email": "sender.one@example.test",
        "telephone": "0600000001",
        "adresse": "Rabat",
    }
    created = api_client.post("/clients", json=client_data)
    assert created.status_code == 201
    client_id = created.json()["id"]

    assert api_client.post("/clients", json=client_data).status_code == 409
    assert api_client.get("/clients").status_code == 200
    assert api_client.get("/clients?page=1&page_size=1&sort_order=asc").status_code == 200
    assert api_client.get(f"/clients/{client_id}").status_code == 200
    assert api_client.get(
        f"/clients/by-email/{client_data['email']}"
    ).status_code == 200
    assert api_client.get("/clients?sort_by=invalid").status_code == 400
    assert api_client.get("/clients?page_size=0").status_code == 422
    assert api_client.patch(
        f"/clients/{client_id}",
        json={"nom": "Updated"},
    ).status_code == 200
    assert api_client.patch(f"/clients/{client_id}", json={}).status_code == 200
    assert api_client.patch(
        f"/clients/{client_id}",
        json={"nom": None},
    ).status_code == 400

    spare_client = {
        **client_data,
        "email": "sender.spare@example.test",
    }
    spare_id = api_client.post("/clients", json=spare_client).json()["id"]
    assert api_client.delete(f"/clients/{spare_id}").status_code == 204
    assert api_client.get(f"/clients/{spare_id}").status_code == 404

    assert api_client.post("/clients", json={"nom": "Incomplete"}).status_code == 422


def test_recipient_zone_and_driver_routes(api_client):
    recipient_data = {
        "nom": "Test",
        "prenom": "Recipient",
        "email": "recipient@example.test",
        "telephone": "0600000002",
        "adresse": "Fes",
    }
    recipient = api_client.post("/destinataires", json=recipient_data)
    assert recipient.status_code == 201
    recipient_id = recipient.json()["id"]
    assert api_client.get("/destinataires").status_code == 200
    assert api_client.get(f"/destinataires/{recipient_id}").status_code == 200
    assert api_client.patch(
        f"/destinataires/{recipient_id}",
        json={"adresse": "Updated address"},
    ).status_code == 200
    assert api_client.patch(
        f"/destinataires/{recipient_id}",
        json={},
    ).status_code == 200
    spare_recipient = api_client.post(
        "/destinataires",
        json={**recipient_data, "email": "recipient.spare@example.test"},
    ).json()
    assert api_client.delete(
        f"/destinataires/{spare_recipient['id']}"
    ).status_code == 204

    zone_data = {"nom": "Central", "code_postal": "10000"}
    zone = api_client.post("/zones", json=zone_data)
    assert zone.status_code == 201
    zone_id = zone.json()["id"]
    assert api_client.get("/zones").status_code == 200
    assert api_client.get(f"/zones/{zone_id}").status_code == 200
    assert api_client.get("/zones/code-postal/10000").status_code == 200
    assert api_client.patch(
        f"/zones/{zone_id}",
        json={"nom": "Central updated"},
    ).status_code == 200
    assert api_client.patch(f"/zones/{zone_id}", json={}).status_code == 200
    spare_zone = api_client.post(
        "/zones",
        json={"nom": "Unused", "code_postal": "20000"},
    ).json()
    assert api_client.delete(f"/zones/{spare_zone['id']}").status_code == 204

    driver_data = {
        "nom": "Test",
        "prenom": "Driver",
        "telephone": "0600000003",
        "vehicule": "Van",
        "zone_assignee_id": zone_id,
    }
    driver = api_client.post("/livreurs", json=driver_data)
    assert driver.status_code == 201
    driver_id = driver.json()["id"]
    assert api_client.get("/livreurs").status_code == 200
    assert api_client.get(f"/livreurs?zone_id={zone_id}").status_code == 200
    assert api_client.get(f"/livreurs/{driver_id}").status_code == 200
    assert api_client.patch(
        f"/livreurs/{driver_id}",
        json={"telephone": "0600000004"},
    ).status_code == 200
    assert api_client.patch(f"/livreurs/{driver_id}", json={}).status_code == 200
    spare_driver = api_client.post(
        "/livreurs",
        json={
            "nom": "Spare",
            "prenom": "Driver",
            "telephone": "0600000005",
            "vehicule": "Bike",
        },
    ).json()
    assert api_client.delete(f"/livreurs/{spare_driver['id']}").status_code == 204


def test_parcel_and_history_routes(api_client):
    client = api_client.post(
        "/clients",
        json={
            "nom": "Test",
            "prenom": "Sender",
            "email": "parcel.sender@example.test",
            "telephone": "0600000010",
            "adresse": "Rabat",
        },
    ).json()
    recipient = api_client.post(
        "/destinataires",
        json={
            "nom": "Test",
            "prenom": "Recipient",
            "email": "parcel.recipient@example.test",
            "telephone": "0600000011",
            "adresse": "Casa",
        },
    ).json()
    zone = api_client.post(
        "/zones",
        json={"nom": "Delivery", "code_postal": "30000"},
    ).json()
    driver = api_client.post(
        "/livreurs",
        json={
            "nom": "Test",
            "prenom": "Driver",
            "telephone": "0600000012",
            "vehicule": "Van",
            "zone_assignee_id": zone["id"],
        },
    ).json()

    parcel_data = {
        "description": "Test parcel",
        "poids": "2.50",
        "priorite": "high",
        "ville_destination": "Rabat",
        "id_livreur": driver["id"],
        "id_client_expediteur": client["id"],
        "id_destinataire": recipient["id"],
        "id_zone": zone["id"],
    }
    parcel = api_client.post("/colis", json=parcel_data)
    assert parcel.status_code == 201
    parcel_id = parcel.json()["id"]
    assert parcel.json()["statut"] == "créé"

    second_parcel = api_client.post(
        "/colis",
        json={
            **parcel_data,
            "description": "Second parcel",
            "priorite": "normal",
            "ville_destination": "Casa",
            "id_livreur": None,
        },
    )
    assert second_parcel.status_code == 201

    assert api_client.get("/colis").status_code == 200
    assert len(api_client.get("/colis?status=créé").json()) == 2
    assert len(api_client.get(f"/colis?zone_id={zone['id']}").json()) == 2
    assert len(
        api_client.get("/colis?ville_destination=Rabat&priorite=high").json()
    ) == 1
    assert len(api_client.get(f"/colis?livreur_id={driver['id']}").json()) == 1
    assert api_client.get(f"/colis/{parcel_id}").status_code == 200

    assert api_client.patch(
        f"/colis/{parcel_id}",
        json={"description": "Updated parcel", "statut": "collecté"},
    ).status_code == 200
    for status_value in ("en stock", "en transit", "livré"):
        assert api_client.patch(
            f"/colis/{parcel_id}",
            json={"statut": status_value},
        ).status_code == 200
    assert api_client.patch(
        f"/colis/{parcel_id}",
        json={"statut": "créé"},
    ).status_code == 400

    invalid_foreign_key = api_client.post(
        "/colis",
        json={**parcel_data, "id_zone": 99999},
    )
    assert invalid_foreign_key.status_code == 409

    history = api_client.get(f"/historique/by-colis/{parcel_id}")
    assert history.status_code == 200
    assert len(history.json()) == 5
    assert len(api_client.get("/historique").json()) == 6
    assert len(
        api_client.get(f"/historique/by-livreur/{driver['id']}").json()
    ) == 5
    history_id = history.json()[0]["id"]
    assert api_client.get(f"/historique/{history_id}").status_code == 200
    assert api_client.get("/historique/99999").status_code == 404

    assert api_client.delete(f"/colis/{parcel_id}").status_code == 409
    assert api_client.delete(
        f"/clients/{client['id']}"
    ).status_code == 409
    assert api_client.delete(
        f"/destinataires/{recipient['id']}"
    ).status_code == 409
    assert api_client.delete(
        f"/livreurs/{driver['id']}"
    ).status_code == 409
    assert api_client.delete(f"/zones/{zone['id']}").status_code == 409
