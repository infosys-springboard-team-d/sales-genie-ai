# Cross-Team Activity (Day 48) — Detailed 5-Minute Knowledge-Transfer Log

- **Activity ID:** `CROSS-48` (Day 48 — Cross-Team Knowledge Transfer)
- **Objective:** Each Team-D member presents another teammate's module for **5 minutes** (architecture, code structure, data flow, edge cases, and live Q&A) so every intern understands the full **SalesGenie AI** stack end-to-end.
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Team:** **Team-D (Batch 4)** — Mentor: **JAYASRI V**
- **Session Date:** 2026-12-18
- **Session Duration:** 45 Minutes (5 × 5-minute presentations + 20 minutes cross-module Q&A and handoff verification)

---

## 1. Session Agenda & Knowledge-Transfer Matrix

| Slot | Presenter | Primary Role | Teammate's Module Presented | Original Owner | Time |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **1** | **PARVATHRAJ B** | Project Lead / DB & DevOps | **QA Automation, Coverage, Load & Security Testing** | Ekansh Agnihotri | 5 min |
| **2** | **SHAIK PARVEENA** | Backend Developer | **AI Provider Cascade, LangGraph & Readiness Scoring** | RAGHAVI NANDANA Y | 5 min |
| **3** | **RAGHAVI NANDANA Y** | AI/ML Engineer | **PostgreSQL 16 Schema, Alembic Migrations & Docker DevOps** | PARVATHRAJ B | 5 min |
| **4** | **PRIYADARSHINI J** | Frontend Developer | **FastAPI Auth/RBAC, Atomic CSV & CRM Integration APIs** | SHAIK PARVEENA | 5 min |
| **5** | **Ekansh Agnihotri** | QA / Test Engineer | **Streamlit UI, Dashboard/Kanban, Theme Tokens & State Safety** | PRIYADARSHINI J | 5 min |

---

## 2. Detailed Module-by-Module Presentation Logs

### 2.1 Slot 1 — PARVATHRAJ B Presenting QA & Security Testing *(Ekansh's Module)*
- **Files Covered:** `tests/pytest.ini`, `tests/unit/`, `tests/api/test_auth.py`, `tests/api/test_api_and_security.py`, `tests/qa_final/run_playwright_workflows_and_search.py`, `tests/qa_final/run_responsive_16_audit.py`, `tests/load/locustfile.py`, `docs/QA-01`–`QA-04`.
- **Architecture & Workflow Explained:**
  1. **Isolated Test Execution:** How `tests/pytest.ini` isolates test runs from the live local database using clean SQLite/Postgres fixtures, achieving **35 passing regression tests** and **75% total coverage** (`db/models.py` 100%, `db/database.py` 100%, `api/scoring.py` 96%, `api/schemas.py` 93%).
  2. **Security & Injection Suite (`QA-03`):** Explained how `test_auth.py` and `test_api_and_security.py` verify that unauthenticated requests receive `401 AUTHENTICATION_REQUIRED`, non-admin users receive `403` on `/api/v1/admin/user-requests`, and SQL injection / XSS strings are neutralized by SQLAlchemy bound parameters and `html.escape(...)`.
  3. **Browser E2E & 16-Viewport Responsive Audit:** Walked through how Playwright verifies `11/11` UI workflows (`Add Lead`, `Leads` search, `Outreach`, `Conversations`, `Dashboard`) and `16/16` screen sizes from `320×568` mobile to `1920×1080` desktop with `0px` horizontal overflow and `0` console/page errors.
  4. **Load Testing (`QA-02`):** Explained Locust ramp profiles (`10`, `25`, `50` virtual users) producing `15,042` total requests with `0` failures and aggregated `p95 = 54 ms` at 50 users.
- **Cross-Team Q&A Highlight:**
  - *Question (from Priyadarshini):* "How does the 16-viewport audit catch Streamlit layout regressions?"
  - *Answer:* It checks `document.documentElement.scrollWidth <= window.innerWidth`, scans for `[data-testid="stException"]`, and asserts button accessibility across every viewport.

---

### 2.2 Slot 2 — SHAIK PARVEENA Presenting AI Cascade & Scoring *(Raghavi's Module)*
- **Files Covered:** `api/ai_provider_factory.py`, `api/provider_cascade.py`, `api/model_provider.py`, `api/analysis.py`, `api/outreach.py`, `api/conversations.py`, `api/scoring.py`.
- **Architecture & Workflow Explained:**
  1. **Configurable Provider Cascade:** `get_chat_provider_configs()` reads `AI_PROVIDER_ORDER` (e.g., `google,xai,ollama`), validates no duplicates or unsupported names, skips providers missing API keys with a warning, and builds `AnalysisProviderCascade`, `OutreachProviderCascade`, and `ConversationProviderCascade`.
  2. **Automatic Failover (`run_provider_cascade`):** Requests hit the primary cloud model (`gemini-3.5-flash-lite` via `generativelanguage.googleapis.com/v1beta/openai/chat/completions`) first; on HTTP error, timeout, or schema failure, execution automatically falls back to local `ollama` (`llama3.2:latest` at `http://host.docker.internal:11434`).
  3. **Structured Output Enforcement:** `request_structured_chat` enforces strict Pydantic JSON validation so malformed LLM responses never reach the database or UI.
  4. **Explainable 0–100 Readiness Scoring (`api/scoring.py`):** Walked through `score_lead` and `score_sales_readiness`—four `0–25` pillars (**Fit**, **Engagement**, **Intent**, **Decision Readiness**) plus `rationale` text and `recommend_next_action` rules.
- **Cross-Team Q&A Highlight:**
  - *Question (from Ekansh):* "What happens if both Gemini and Ollama are offline?"
  - *Answer:* The cascade exhausts configured providers and returns a structured `503` service-unavailable error rather than silently failing or returning fabricated data.

---

### 2.3 Slot 3 — RAGHAVI NANDANA Y Presenting PostgreSQL, Alembic & Docker *(Parvathraj's Module)*
- **Files Covered:** `compose.yaml`, `docker/backend.Dockerfile`, `docker/frontend.Dockerfile`, `docker/load.Dockerfile`, `alembic/versions/0001`–`0005`, `db/database.py`, `db/models.py`, `.github/workflows/database-migrations.yml`.
- **Architecture & Workflow Explained:**
  1. **3-Tier Container Stack:** `postgres` (`postgres:16-alpine`) → `backend` (`python:3.11-slim`, runs `alembic upgrade head` then Uvicorn on `8000` mapped to `127.0.0.1:8001`) → `frontend` (`python:3.11-slim`, Streamlit on `127.0.0.1:8501`).
  2. **Security & Health Dependencies:** All host ports bind strictly to `127.0.0.1`; `POSTGRES_PASSWORD` is required via `${POSTGRES_PASSWORD:?}`; containers run as non-root `uid=10001(salesgenie)`; `backend` waits on `postgres: service_healthy` and `frontend` waits on `backend: service_healthy`.
  3. **Alembic Migration Chain (`0001`–`0005`):** Explained all 10 relational tables from initial lead/insight/score/draft/activity schema (`0001`) through recommendations (`0002`), conversations & CRM logs (`0003`), sales analytics (`0004`), and users/auth sessions (`0005`).
  4. **CI Parity & Backup Drills:** Explained dual `sqlite` + `postgres` GitHub Actions CI (`upgrade head` → `alembic check` → `pytest db/tests` → `downgrade base`) and live `pg_dump -Fc` / `pg_restore` verification.
- **Cross-Team Q&A Highlight:**
  - *Question (from Shaik):* "How do we reload `.env` changes like a refreshed Salesforce token without rebuilding the image?"
  - *Answer:* Run `docker compose up -d backend`—Docker Compose detects the `env_file` change and recreates the `backend` container in ~10 seconds.

---

### 2.4 Slot 4 — PRIYADARSHINI J Presenting FastAPI Auth, RBAC & CRM APIs *(Shaik's Module)*
- **Files Covered:** `main.py`, `api/auth.py`, `api/deps.py`, `api/schemas.py`, `api/crm.py`, `api/routes/leads.py`, `api/routes/analytics.py`, `docs/authentication.md`.
- **Architecture & Workflow Explained:**
  1. **Argon2id + SHA-256 Auth Lifecycle:** `POST /api/v1/auth/signup` creates a `pending` `member` account (requiring 12+ character password). Only `approved` users can sign in via `POST /api/v1/auth/login`, which issues a 12-hour random bearer token and stores only its SHA-256 `token_hash` in `auth_sessions`.
  2. **Admin Approval & RBAC:** `GET /api/v1/admin/user-requests` and `POST /api/v1/admin/user-requests/{id}/approve|reject` are gated strictly to `role == "admin"`.
  3. **Atomic All-or-Nothing CSV Import:** `POST /api/v1/leads/import` validates UTF-8 encoding, unique headers against `CSV_FIELDS` (`company_name`, `industry`, `contact_name`, `email`, `phone`, `lead_status`), and `CsvLeadInput` rules for every row before committing—rolling back the entire batch on any invalid or duplicate row.
  4. **CRM Adapters (`api/crm.py`):** Explained `SalesforceCrmProvider` and `HubSpotCrmProvider` (creating/updating Contacts, Lifecycle Stages, and Completed Tasks via `/crm/v3/objects/tasks`) and `crm_sync_logs` audit persistence.
- **Cross-Team Q&A Highlight:**
  - *Question (from Parvathraj):* "Why did HubSpot show `SalesGenie Call` under Tasks instead of Notes?"
  - *Answer:* `HubSpotCrmProvider.sync_activity` writes logged activities to `/crm/v3/objects/tasks` with `hs_task_status: "COMPLETED"` and puts the activity details in `hs_task_body`.

---

### 2.5 Slot 5 — Ekansh Agnihotri Presenting Streamlit UI, Dashboard & CSS *(Priyadarshini's Module)*
- **Files Covered:** `app.py`, `ui/client.py`, `ui/styles.py`, `ui/styles.css`, `ui/pages/dashboard.py`, `ui/pages/leads.py`, `ui/pages/outreach.py`, `ui/pages/conversations.py`, `ui/pages/admin.py`.
- **Architecture & Workflow Explained:**
  1. **Session Restore & Auth Gate (`app.py`):** Uses `extra_streamlit_components.CookieManager` (`salesgenie_access_token`, `SameSite=Strict`) to restore active sessions across page refreshes and validate via `GET /api/v1/auth/me`.
  2. **Dashboard & 5-Stage Kanban (`ui/pages/dashboard.py`):** Renders 4 live KPI cards, a `2×2` interactive Altair chart grid (`Pipeline Funnel`, `Status Breakdown` donut, `Lead Intake Trend`, `Top Industries`), a 5-column Kanban board, follow-up recommendations, and the `Saved analytics snapshots` expander.
  3. **Safe Navigation (`_pending_navigation`):** Explained how clicking a lead card from Dashboard sets `_pending_navigation` in `st.session_state` before rerun so Streamlit never raises widget-state mutation errors.
  4. **Dual-Theme CSS Architecture (`ui/styles.css`):** Explained CSS custom properties (`--sg-canvas`, `--sg-surface`, `--sg-ink`, `--sg-primary`) supporting instant Light/Dark switching plus scoped `.sg-auth-panel-marker` styling for the centered dark SaaS login card.

---

## 3. Backup & Handoff Readiness Matrix

| Module / Demo Segment | Primary Owner | Verified Backup Presenter | Handoff Confidence |
| :--- | :--- | :--- | :---: |
| Auth, Leads & CSV Import | SHAIK PARVEENA / PRIYADARSHINI J | PARVATHRAJ B / Ekansh Agnihotri | **High** |
| AI Company Intelligence & Scoring | RAGHAVI NANDANA Y | SHAIK PARVEENA | **High** |
| Conversations & Salesforce/HubSpot Sync | SHAIK PARVEENA | PRIYADARSHINI J / PARVATHRAJ B | **High** |
| Dashboard, Charts, Kanban & Theme | PRIYADARSHINI J | Ekansh Agnihotri | **High** |
| Docker, PostgreSQL, CI/CD & Benchmarks | PARVATHRAJ B | RAGHAVI NANDANA Y | **High** |

---

## 4. Tracker Entry (`Cross-Team` — Day 48)
- **Day:** `48` | **Output:** `Knowledge-transfer log` | **Status:** `Done`
- **Remarks:** `All 5 Team-D members completed 5-minute cross-module presentations (QA, AI Cascade, DB/Docker, Auth/CRM APIs, Dashboard/CSS) with live Q&A and full backup handoff readiness.`
