# YouLogiX

YouLogiX is a parcel-delivery management API for organizing senders, recipients, delivery drivers, zones, parcels, and parcel status history.

## Features

- Manage clients, recipients, drivers, zones, and parcels.
- Search and filter parcels by status, zone, city, priority, and assigned driver.
- Record parcel status history when a parcel is created or its status changes.
- View parcel history by parcel or driver.
- Browse the REST API with Swagger UI or ReDoc.

## Technology

- Python and FastAPI
- SQLAlchemy 2
- PostgreSQL
- Alembic
- Pydantic 2

## Run with Docker Compose

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. Update the values in `.env`, especially database and pgAdmin passwords. Keep `.env` private and do not commit it.

3. Build and start the application:

   ```bash
   docker compose up -d --build
   ```

4. Apply database migrations:

   ```bash
   docker compose exec api alembic upgrade head
   ```

5. Check that the services are running:

   ```bash
   docker compose ps
   ```

The API is available at <http://localhost:8000>.

## API documentation

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
- OpenAPI JSON: <http://localhost:8000/openapi.json>

In Swagger, expand an endpoint, select **Try it out**, enter the request data, and select **Execute**.

## Main endpoints

| Module | Main routes |
| --- | --- |
| Clients | `GET` and `POST /clients`; `GET`, `PATCH`, and `DELETE /clients/{client_id}`; lookup by email |
| Recipients | `GET` and `POST /destinataires`; `GET`, `PATCH`, and `DELETE /destinataires/{destinataire_id}` |
| Drivers | `GET` and `POST /livreurs`; `GET`, `PATCH`, and `DELETE /livreurs/{livreur_id}`; filter by zone |
| Zones | `GET` and `POST /zones`; `GET`, `PATCH`, and `DELETE /zones/{zone_id}`; lookup by postal code |
| Parcels | `GET` and `POST /colis`; `GET`, `PATCH`, and `DELETE /colis/{colis_id}`; list filters |
| Status history | Read history at `/historique`, `/historique/by-colis/{colis_id}`, and `/historique/by-livreur/{livreur_id}` |

List routes support pagination. Parcel status values are `créé`, `collecté`, `en stock`, `en transit`, and `livré`.

History is generated automatically for parcel creation and status changes. History is read-only through the API, and deleting a parcel with history is blocked to preserve the audit trail.

## Project layout

Each logistics module is organized by feature and contains its API router, schemas, mapper, service, repository, and database model. The request flow is:

```text
Router -> Service -> Repository -> PostgreSQL
```

## Database migrations

Create a migration after changing database models:

```bash
docker compose exec api alembic revision --autogenerate -m "describe the change"
```

Review the generated migration, then apply it:

```bash
docker compose exec api alembic upgrade head
```

Check the current migration:

```bash
docker compose exec api alembic current
```

## Tests

Run the test suite in the API container:

```bash
docker compose run --rm --no-deps api pytest -q
```

The route tests use fake data and are intended to use an isolated in-memory database, not PostgreSQL. The current tests require an `api_client` fixture in `tests/conftest.py`; that fixture file is currently missing, so restore or add it before running the command.

## Chatbot status

The `LLM_API_URL` setting is present as a configuration placeholder. The chatbot endpoint and vLLM integration are not implemented yet.