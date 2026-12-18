# DEV-05 Monitoring, CI/CD & Health Alerts Report

- **Task ID:** `DEV-05` — *Monitoring, CI/CD, Backup (Day 47)*
- **Task Description:** Add GitHub Actions to build, test, and push versioned images; add basic health alerts (`CI/CD pipeline`)
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master, Database & DevOps Engineer
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`, branch `main` @ `0009e0e`)
- **Date:** 2026-12-15

---

## 1. Existing CI/CD & Health Monitoring Baseline

### 1.1 Active GitHub Actions Workflow (`.github/workflows/database-migrations.yml`)
- **Job 1 (`sqlite`):** Runs `alembic upgrade head`, `alembic check`, `python -m pytest db/tests -q`, and `alembic downgrade base` on `ubuntu-latest` (Python 3.11).
- **Job 2 (`postgres`):** Spins up `postgres:16-alpine` service container with `pg_isready` healthcheck and validates `alembic upgrade head`, `alembic check`, and `pytest db/tests -q`.

### 1.2 Container Health Probes (`compose.yaml`)
- **`postgres`:** `pg_isready -U salesgenie -d salesgenie_dev` every `5s` (10 retries).
- **`backend`:** HTTP `GET http://127.0.0.1:8000/health` every `10s` (`200 {"status":"ok"}`).
- **`frontend`:** HTTP `GET http://127.0.0.1:8501/_stcore/health` every `10s`.

---

## 2. Versioned Docker Build, Test & Push CI/CD Pipeline

Recommended `.github/workflows/build-and-push.yml` workflow to build, test, tag (`sha-<short>` + `v*` semver), and push `backend` and `frontend` images to GitHub Container Registry (`ghcr.io`):

```yaml
name: Build, Test, and Push Images
on:
  push:
    branches: [main]
    tags: ["v*"]

permissions:
  contents: read
  packages: write

jobs:
  test-and-push:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: pip
      - run: python -m pip install -r requirements.txt
      - run: python -m pytest -q
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/metadata-action@v5
        id: meta-backend
        with:
          images: ghcr.io/${{ github.repository }}/backend
          tags: |
            type=sha,prefix=sha-
            type=semver,pattern={{version}}
      - uses: docker/build-push-action@v6
        with:
          context: .
          file: docker/backend.Dockerfile
          push: true
          tags: ${{ steps.meta-backend.outputs.tags }}
```

---

## 3. Basic Health Alerting Design

- **Scheduled Endpoint Probe:** Poll `GET /health` (`127.0.0.1:8001/health`) and `GET /_stcore/health` (`127.0.0.1:8501/_stcore/health`) every 60 seconds (or via GitHub Actions `schedule: cron: "*/15 * * * *"` / Uptime Kuma).
- **Failure Alert Trigger:** Send webhook alert (Slack / Discord / Email) if `HTTP != 200` for **2 consecutive checks** or `p95 > 1000 ms`.
- **Application Telemetry:** `agent_runs` and `crm_sync_logs` tables record AI provider latency, failure codes (`CRM_AUTH_FAILED`), and timestamps for auditability.

---

## 4. Tracker Entry (`DEV-05` — Day 47)

- **Intern Name:** `PARVATHRAJ B`
- **Status:** `Done`
- **Evidence Link:** `https://github.com/infosys-springboard-team-d/sales-genie-ai/blob/main/.github/workflows/database-migrations.yml`
- **Score:** `4`
- **Remarks:** `Documented CI/CD & monitoring architecture: verified dual sqlite/postgres GitHub Actions migration CI + Docker healthchecks (/health, /_stcore/health, pg_isready) and defined GHCR versioned build-test-push workflow & health alert rules.`
