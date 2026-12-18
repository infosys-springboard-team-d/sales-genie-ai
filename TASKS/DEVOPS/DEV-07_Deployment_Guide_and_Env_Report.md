# DEV-07 Deployment Guide & `.env.example` Documentation

- **Task ID:** `DEV-07` — *Documentation and Knowledge Transfer (Day 48)*
- **Task Description:** Finalize the deployment guide and `.env.example` (`Deployment documentation`)
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master, Database & DevOps Engineer
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`, branch `main` @ `0009e0e`)
- **Date:** 2026-12-15

---

## 1. Prerequisites
- Docker Desktop / Docker Engine with Compose v2 (`docker compose`)
- Python 3.11+ (for local CLI / tests)
- Optional: Ollama running on host (`127.0.0.1:11434`) with `llama3.2:latest` pulled (`ollama pull llama3.2:latest`)
- Optional: Google Gemini API key, Salesforce Connected App OAuth token, HubSpot Private App token

---

## 2. Environment Configuration (`.env.example` Audit)

Copy `.env.example` to `.env` (never commit `.env`):
```powershell
Copy-Item .env.example .env
```

| Group | Variables | Purpose / Notes |
| :--- | :--- | :--- |
| **PostgreSQL** | `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL` | `POSTGRES_PASSWORD` is mandatory in `compose.yaml`. Use `salesgenie_dev` / `salesgenie` locally. |
| **Auth & URLs** | `API_BASE_URL`, `AUTH_COOKIE_SECURE` | Keep `AUTH_COOKIE_SECURE=false` on `http://127.0.0.1:8501`; set `true` behind HTTPS in production. |
| **AI Cascade** | `AI_PROVIDER_ORDER`, `GOOGLE_API_KEY`, `GOOGLE_AI_MODEL`, `XAI_API_KEY`, `XAI_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL` | Default order: `google,xai,ollama`. Recommended Gemini model: `gemini-3.5-flash-lite`. |
| **Salesforce CRM** | `SALESFORCE_INSTANCE_URL`, `SALESFORCE_ACCESS_TOKEN`, `SALESFORCE_API_VERSION`, `SALESFORCE_STATUS_MAPPING`, `SALESFORCE_DEAL_STAGE_MAPPING` | API version `v61.0`. Refresh short-lived OAuth token in `.env` and run `docker compose up -d backend`. |
| **HubSpot CRM** | `HUBSPOT_ACCESS_TOKEN`, `HUBSPOT_LIFECYCLE_STAGE_MAPPING`, `HUBSPOT_DEAL_STAGE_MAPPING` | Private App token with Contacts & Tasks scopes. |

---

## 3. Step-by-Step Docker Deployment

1. **Build & start all services:**
   ```powershell
   docker compose up -d --build
   ```
   `backend` automatically runs `python -m alembic upgrade head` before starting Uvicorn (`8000` → host `127.0.0.1:8001`).

2. **Verify service health:**
   ```powershell
   docker compose ps
   Invoke-WebRequest -Uri http://127.0.0.1:8001/health -UseBasicParsing
   ```
   Expected: `postgres`, `backend`, and `frontend` all `Up (healthy)`, and `/health` returns `200 {"status":"ok"}`.

3. **Create initial Admin user (first-time setup):**
   Run the admin bootstrap CLI inside `backend` (documented in `docs/authentication.md`), then sign in at `http://127.0.0.1:8501` and approve team member requests via **Access Requests**.

4. **Access Points:**
   - **Web UI (Streamlit):** `http://127.0.0.1:8501`
   - **API & Swagger Docs:** `http://127.0.0.1:8001/docs`
   - **PostgreSQL:** `127.0.0.1:5432`

---

## 4. Day-2 Operations Quick Reference
- **Reload after `.env` change:** `docker compose up -d backend`
- **View logs:** `docker compose logs -f backend frontend`
- **Stop stack (keep DB data):** `docker compose down`
- **Run DB migration tests:** `python -m pytest db/tests -q`

---

## 5. Tracker Entry (`DEV-07` — Day 48)

- **Intern Name:** `PARVATHRAJ B`
- **Status:** `Done`
- **Evidence Link:** `https://github.com/infosys-springboard-team-d/sales-genie-ai/blob/main/.env.example`
- **Score:** `4`
- **Remarks:** `Finalized end-to-end deployment guide and audited all 19 variables in .env.example (PostgreSQL, Auth, Gemini/Ollama cascade, Salesforce/HubSpot CRM), Docker startup, Alembic auto-migration, and Day-2 ops commands.`
