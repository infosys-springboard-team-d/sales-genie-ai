# DEV-01 Security & Gap Audit Report (DevOps & Database)

- **Task ID:** `DEV-01` — *Gap Audit and Planning (Day 41)*
- **Task Description:** Review compose files and secrets; confirm `.env` is not in Git (Security checklist)
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master, Database & DevOps Engineer
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`, branch `main` @ `0009e0e`)
- **Audit Date:** 2026-12-15

---

## 1. Executive Summary

A full security, secret-hygiene, container, and database audit was conducted across the SalesGenie AI repository (`compose.yaml`, `docker/*.Dockerfile`, `.gitignore`, `.env.example`, `alembic/versions/*`, `docs/authentication.md`, and `.github/workflows/database-migrations.yml`).

- **Git & Secret Hygiene:** **PASS** — `.env` is excluded in `.gitignore`, untracked in Git, and has **0 commits** across the entire Git history.
- **Container & Network Isolation:** **PASS** — All host-published ports (`5432`, `8001`, `8501`) bind strictly to `127.0.0.1`; application containers run as non-root UID `10001` (`salesgenie`) on `python:3.11-slim`.
- **Database & Auth Security:** **PASS** — PostgreSQL 16 (`postgres:16-alpine`) enforces `0001`–`0005` Alembic migrations, Argon2id password hashes, SHA-256 `token_hash` session storage, and zero raw-transcript persistence.
- **Gaps Identified:** **4 operational/production-hardening gaps** were documented with concrete mitigations (Salesforce short-lived OAuth tokens, `AUTH_COOKIE_SECURE=false` for local HTTP, host `5432` port exposure in production, and `.dockerignore` / runtime secrets rotation).

---

## 2. Git & `.env` Secret Hygiene Audit

| Check | Command / Source Inspected | Observed Result | Status |
| :--- | :--- | :--- | :---: |
| `.env` ignored by Git | `.gitignore` (line 1) | Contains `.env` | **PASS** |
| `.env` not tracked in working tree | `git ls-files .env .env.*` | Returns only `.env.example` | **PASS** |
| `.env` never committed in history | `git log --all --full-history --oneline -- .env` | Empty output (`0` commits) | **PASS** |
| Template uses safe placeholders | `.env.example` (lines 1–30) | Uses `replace-with-a-unique-local-password`; all API/CRM keys (`GOOGLE_API_KEY`, `XAI_API_KEY`, `SALESFORCE_ACCESS_TOKEN`, `HUBSPOT_ACCESS_TOKEN`) are empty | **PASS** |

### Audited Environment Variables (`.env.example`)
- **Database:** `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL`
- **Service URLs & Auth:** `API_BASE_URL`, `AUTH_COOKIE_SECURE`
- **AI Providers:** `AI_PROVIDER_ORDER`, `GOOGLE_API_KEY`, `GOOGLE_AI_MODEL`, `XAI_API_KEY`, `XAI_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`
- **CRM Integrations:** `SALESFORCE_INSTANCE_URL`, `SALESFORCE_ACCESS_TOKEN`, `SALESFORCE_API_VERSION`, `SALESFORCE_STATUS_MAPPING`, `SALESFORCE_DEAL_STAGE_MAPPING`, `HUBSPOT_ACCESS_TOKEN`, `HUBSPOT_LIFECYCLE_STAGE_MAPPING`, `HUBSPOT_DEAL_STAGE_MAPPING`

---

## 3. Docker Compose & Container Security Audit

### 3.1 `compose.yaml` Service Matrix

| Service | Image / Build | Host Port Binding | Restart Policy | Healthcheck | Dependency Order |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`postgres`** | `postgres:16-alpine` | `127.0.0.1:${POSTGRES_HOST_PORT:-5432}:5432` | `unless-stopped` | `pg_isready -U ... -d ...` (5s interval, 5s timeout, 10 retries) | Root service |
| **`backend`** | `docker/backend.Dockerfile` | `127.0.0.1:${BACKEND_HOST_PORT:-8001}:8000` | `unless-stopped` | Python `urllib` `GET http://127.0.0.1:8000/health` (10s interval, 3s timeout, 5 retries, 30s start) | Waits on `postgres: service_healthy` |
| **`frontend`** | `docker/frontend.Dockerfile` | `127.0.0.1:8501:8501` | `unless-stopped` | Python `urllib` `GET http://127.0.0.1:8501/_stcore/health` (10s interval, 3s timeout, 5 retries, 30s start) | Waits on `backend: service_healthy` |
| **`locust`** *(profile: `load`)* | `docker/load.Dockerfile` | None | None | N/A (manual profile only) | Waits on `backend: service_healthy` |

### 3.2 Container Hardening Observations
- **No Hardcoded Credentials in `compose.yaml`:** `POSTGRES_PASSWORD` uses `${POSTGRES_PASSWORD:?Set POSTGRES_PASSWORD in your local .env}`, causing Docker Compose to fail fast rather than boot with an empty or default password.
- **Runtime-Only Secret Injection:** `backend` loads `.env` via `env_file: .env`, while `frontend` intentionally receives **no** `.env` file and **no** DB credentials—it only communicates over internal Docker HTTP (`API_BASE_URL: http://backend:8000`).
- **Loopback Network Binding:** Every published port uses `127.0.0.1:<port>:<port>`, preventing accidental LAN/WAN exposure during local development and demos.
- **Non-Root Execution (`UID 10001`):** Both `docker/backend.Dockerfile` and `docker/frontend.Dockerfile` build on `python:3.11-slim`, create `useradd --create-home --uid 10001 salesgenie`, `chown -R salesgenie:salesgenie /app`, and switch to `USER salesgenie`.
- **Automatic Schema Sync on Boot:** `backend` runs `python -m alembic upgrade head && exec python -m uvicorn main:app --host 0.0.0.0 --port 8000`.
- **Persistent Storage:** PostgreSQL data is isolated in named volume `salesgenie-postgres-data:/var/lib/postgresql/data`.

---

## 4. Database, Migrations & Auth Security Audit

### 4.1 Alembic Migration Chain (`alembic/versions/`)
1. `0001_initial_schema.py` — Core lead, insight, score, draft, activity, and batch tables
2. `0002_milestone2_recommendations.py` — Readiness recommendations & outreach extensions
3. `0003_milestone3_conversations_crm.py` — Conversation summaries & CRM sync audit logs
4. `0004_milestone4_sales_analytics.py` — `sales_analytics` snapshot storage
5. `0005_users_and_auth_sessions.py` — `users` & `auth_sessions` RBAC tables

### 4.2 Database Security Controls
- **Password Hashing:** `users.password_hash` uses **Argon2** (never plaintext or fast hashes).
- **Session Token Storage:** `auth_sessions.token_hash` stores **SHA-256** hashes of 12-hour random bearer tokens; raw tokens are never stored in PostgreSQL.
- **Role & Status Enforcement:** Database `CHECK` constraints restrict `role` (`admin` / `member`) and `status` (`pending` / `approved` / `rejected` / `disabled`), with a unique case-insensitive expression index on normalized email.
- **AI Privacy Boundary:** Raw call/meeting transcripts are processed transiently in memory and **never persisted** in PostgreSQL; only structured summaries, key points, and action items are saved.
- **Atomic Bulk CSV Import:** CSV uploads validate all rows before commit and roll back the entire transaction on any invalid row.

### 4.3 CI/CD Migration Parity (`.github/workflows/database-migrations.yml`)
- Runs on push/PR across **two parallel jobs**: `sqlite` and `postgres` (`postgres:16-alpine`).
- Both jobs verify `alembic upgrade head`, `alembic check` (no pending un-migrated model drift), `python -m pytest db/tests -q`, and `alembic downgrade base` (clean rollback).

---

## 5. Gap Audit & Remediation Plan

| ID | Risk | Component | Identified Gap | Remediation / Action Plan |
| :---: | :---: | :--- | :--- | :--- |
| **GAP-01** | **Medium** | `api/crm.py` & `.env` | Salesforce OAuth access tokens expire periodically (2h default, max 24h), causing `CRM_AUTH_FAILED` until `.env` is refreshed. | Set Connected App Session Timeout to `1440` min (24h) for dev/demo; implement automated OAuth `refresh_token` exchange in `SalesforceCrmProvider` for production. |
| **GAP-02** | **Medium** | `compose.yaml` & `app.py` | `AUTH_COOKIE_SECURE` defaults to `false` for local HTTP (`127.0.0.1:8501`), and Streamlit's cookie component cannot mark cookies `HttpOnly`. | Enforce `AUTH_COOKIE_SECURE=true` behind a TLS/HTTPS reverse proxy in staging/production and restrict untrusted third-party scripts. |
| **GAP-03** | **Low** | `compose.yaml` | `postgres` publishes `127.0.0.1:5432:5432` to the host for local inspection/Alembic access. | Remove the `ports:` block from `postgres` in production compose overlays so only the internal Docker network can reach `postgres:5432`. |
| **GAP-04** | **Low** | `compose.yaml` (`locust` profile) | `LOCUST_USER_EMAIL` / `LOCUST_USER_PASSWORD` default to empty strings when running load tests unless set in `.env`. | Document dedicated non-admin test credentials for load-testing runs only; never reuse production admin credentials. |

---

## 6. Verification Commands Used

```powershell
# 1. Confirm .env is ignored and never tracked or committed in Git history
git ls-files .env .env.*
git log --all --full-history --oneline -- .env
Select-String -Path ".gitignore" -Pattern "\.env"

# 2. Verify live Docker stack health
docker compose up -d
docker compose ps
```

---

## 7. Tracker Entry (`DEV-01` — Day 41)

- **Intern Name:** `PARVATHRAJ B`
- **Status:** `Done`
- **Evidence Link:** `https://github.com/infosys-springboard-team-d/sales-genie-ai/blob/main/compose.yaml`
- **Score:** `4`
- **Remarks:** `Completed DEV-01 audit: verified .env excluded from Git & history; audited compose.yaml (127.0.0.1 bindings, required POSTGRES_PASSWORD, healthchecks), Dockerfiles (UID 10001 non-root), 0001-0005 Alembic CI parity, Argon2/SHA-256 auth, and 4 remediation items.`
