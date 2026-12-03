# Frontend, Backend Docker, and Dashboard Testing Report

## Frontend container

The Streamlit entry point is `app.py`; navigation loads the pages in
`ui/pages/`. The frontend calls the FastAPI backend through `ui/client.py` and
does not connect directly to PostgreSQL.

`docker/frontend.Dockerfile` uses Python 3.11, installs the root requirements,
copies the application into `/app`, and starts Streamlit on port `8501`.
Compose publishes that port on `127.0.0.1:8501`.

## Backend container

`main.py` creates the FastAPI application and registers the API routers.
`docker/backend.Dockerfile` installs the project requirements, copies the
application into `/app`, applies Alembic migrations, and starts Uvicorn on port
`8000`. Compose publishes the API on `127.0.0.1:8000`.

The backend uses PostgreSQL in Compose, connecting to the `postgres` service.
When run outside Compose, it reads `DATABASE_URL` from the environment and
defaults to SQLite.

## Docker Compose

`compose.yaml` starts three services:

| Service | Role | Host address |
|---|---|---|
| `postgres` | PostgreSQL 16 | `127.0.0.1:5432` |
| `backend` | FastAPI and migrations | `127.0.0.1:8000` |
| `frontend` | Streamlit UI | `127.0.0.1:8501` |

The backend waits for PostgreSQL to become healthy; the frontend waits for the
backend. PostgreSQL data persists in the `salesgenie-postgres-data` volume.
`docker compose down` preserves the volume, while `docker compose down -v`
deletes it.

The frontend and backend images copy source code during build and have no source
bind mount. After code changes, rebuild and recreate the affected container.
For example:

```bash
docker compose build --no-cache frontend
docker compose up -d --no-deps --force-recreate frontend
```

Set `POSTGRES_PASSWORD` in the ignored `.env` before starting Compose. A fresh
database volume is initialized automatically, and the backend applies the
schema migrations on startup.

## Dashboard and testing

The dashboard in `ui/pages/dashboard.py` requests analytics from
`GET /api/v1/analytics/summary` and saves a snapshot through
`POST /api/v1/analytics/refresh`. The frontend displays KPIs, pipeline stages,
follow-up recommendations, and recent automation activity from the API response.

Existing dashboard-related backend tests are in
`db/tests/test_milestone4.py`. They cover empty-database metrics, populated
analytics and pipeline/recommendation results, and snapshot persistence. Run
them with:

```bash
python -m pytest db/tests/test_milestone4.py -q
```

These tests exercise the backend behavior supplying the dashboard; they are not
browser-based tests of Streamlit rendering. Run the full project suite with
`make test`.
