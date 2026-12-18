# SalesGenie AI

**AI-Powered B2B Lead Intelligence, Outreach, CRM Sync & Revenue Analytics**

SalesGenie AI is a local-first, human-in-the-loop B2B sales workspace built with **FastAPI**, **Streamlit**, **PostgreSQL 16**, **LangGraph**, and a multi-provider AI cascade (**Google Gemini 3.5 Flash Lite** primary with **local Ollama `llama3.2`** fallback).

![SalesGenie AI Dashboard](tests/qa_final/screenshots/workflows/header_kpi_dark.png)

---

## Key Features (6 Modules + Auth)

| Module | What It Does |
| :--- | :--- |
| **Auth & Access Requests** | Argon2id password hashing, admin approval workflow, RBAC (`admin` / `member`), and 12-hour revocable bearer sessions. |
| **Dashboard** | 4 live KPI cards, `2x2` interactive Altair charts, 5-stage Kanban Pipeline Board, follow-up recommendations, and saved analytics snapshots. |
| **Leads** | Directory search/filtering, status counts, inline lead editing, and LangGraph AI company intelligence briefs. |
| **Add Lead & Import CSV** | Single prospect intake with deal value, plus atomic all-or-nothing bulk CSV validation and import. |
| **Outreach** | Explainable `0–100` Readiness Score (`Fit`, `Engagement`, `Intent`, `Decision Readiness` `0–25` each), activity logging, and human-reviewed AI email/LinkedIn drafts. |
| **Conversations & CRM Sync** | Call/meeting transcript summarization (**zero raw-transcript retention**) and audited sync to **Salesforce** & **HubSpot**. |

---

## Tech Stack & Architecture

- **Frontend:** Streamlit (`127.0.0.1:8501`) with synchronized Light & Dark themes
- **Backend API:** FastAPI + Pydantic v2 (`127.0.0.1:8001`, Swagger at `/docs`)
- **Database:** PostgreSQL 16 (`postgres:16-alpine`) + Alembic migrations (`0001`–`0005`)
- **AI Cascade:** `AI_PROVIDER_ORDER=google,xai,ollama` (`gemini-3.5-flash-lite` → `llama3.2:latest`)
- **DevOps & CI:** Docker Compose (`uid=10001` non-root containers, healthchecks) + GitHub Actions CI (`sqlite` & `postgres`)

---

## Quick Start (Docker Compose)

1. **Configure environment variables:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Set `POSTGRES_PASSWORD` (and optional `GOOGLE_API_KEY`, `SALESFORCE_*`, `HUBSPOT_ACCESS_TOKEN`) in `.env`.

2. **Build and start the stack:**
   ```powershell
   docker compose up -d --build
   ```

3. **Open the workspace:**
   - **Web UI:** `http://127.0.0.1:8501`
   - **API Docs:** `http://127.0.0.1:8001/docs`
   - **Health Check:** `http://127.0.0.1:8001/health`

---

## Documentation & Reports

- **DevOps & Database Reports (`DEV-01` to `DEV-07`):** [`TASKS/DEVOPS/`](TASKS/DEVOPS/)
- **Authentication & RBAC Guide:** [`docs/authentication.md`](docs/authentication.md)
- **Full Project Reference Guide:** [`reports/SalesGenie_Complete_Project_Guide.md`](reports/SalesGenie_Complete_Project_Guide.md)
- **QA & Load Test Reports:** [`docs/`](docs/) & [`reports/load-tests/`](reports/load-tests/)

---

## Team — Infosys Springboard (Team-D)

*Guided by **JAYASRI V** (Infosys Springboard Mentor)*

| Member | Role |
| :--- | :--- |
| **PARVATHRAJ B** | Project Lead / Scrum Master, Database & DevOps |
| **SHAIK PARVEENA** | Backend Developer |
| **RAGHAVI NANDANA Y** | AI/ML Engineer |
| **PRIYADARSHINI J** | Frontend Developer |
| **Ekansh Agnihotri** | QA / Test Engineer |
