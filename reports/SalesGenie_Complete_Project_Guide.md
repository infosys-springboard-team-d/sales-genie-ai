# SalesGenie AI — Complete Project Guide (From Scratch Through Milestone 4)

**Project:** SalesGenie AI (B2B Lead Intelligence, Outreach, Conversation Summarization, CRM Sync & Sales Analytics Platform)  
**Team:** Infosys Springboard Team D  
**Last Updated:** 8 December 2026  

---

## 1. Project Overview & Purpose

**SalesGenie AI** is an end-to-end, local-first B2B Revenue Intelligence workspace built with **FastAPI**, **Streamlit**, **PostgreSQL 16 / SQLite**, **Alembic**, **LangGraph**, and a configurable **multi-provider AI cascade** (**Google Gemini** + **xAI** + local **Ollama**).

It solves the fragmented B2B sales workflow by uniting six operational modules around a single Lead ID:

1. **Module 1 — Lead Management & Bulk CSV Import** (`Add Lead`, `Import CSV`, `Leads` Directory)
2. **Module 2 — Company Intelligence** (LangGraph + AI company summary, potential needs, opportunities, and `0–100` Qualification Score)
3. **Module 3 — Personalized Outreach Generation** (AI email/message drafts with human-in-the-loop editing, download, Gmail, and `mailto:` export)
4. **Module 4 — Lead Scoring & Follow-Up Recommendations** (Explainable `0–100` Enterprise Sales-Readiness Index + prioritized Next-Best-Action panel)
5. **Module 5 — Conversation Intelligence & CRM Execution** (AI call/meeting transcript summarization without storing raw transcripts + Salesforce & HubSpot synchronization)
6. **Module 6 — Sales Analytics & Automation Dashboard** (Live KPIs, 2x2 Altair charts, 5-stage Kanban Pipeline Board, saved `sales_analytics` snapshots, and automated follow-up recommendations)

### Core Guardrails & Governance
- **Human-in-the-Loop:** SalesGenie AI never auto-sends emails and never auto-creates CRM deals/opportunities; human review is required before sending or syncing.
- **Privacy Boundary:** Raw call/meeting transcripts are never persisted in the database—only structured `summary`, `key_points[]`, and `action_items[]` are saved.
- **Credential Hygiene:** Real API keys and CRM tokens live strictly in the gitignored/dockerignored `.env` file and are never logged or committed.
- **Evidence-Grounded AI:** Prompts and strict Pydantic schemas (`AnalysisContent`, `OutreachDraft`, `ConversationContent`) prevent fabricated company claims or unverified commitments.

---

## 2. Team Members & Role Ownership

| Role | Team Member | Core Responsibilities | Module Scope |
|---|---|---|---|
| **Project Lead / Scrum Master** | **PARVATHRAJ B** | Sprint planning, task allocation, client demo, risk tracking, evaluation sign-off | All modules (oversight) |
| **Backend Developer** | **SHAIK PARVEENA** | FastAPI endpoints, business logic, API security, RBAC audit, CRM integration layer | Modules 1, 3, 4, 5, 6 (API layer) |
| **Database / DevOps Engineer** | **PARVATHRAJ B** | PostgreSQL schema, Alembic migrations, indexing, Docker deployment, CI/CD, monitoring | Modules 1 & 6 (DB), deployment |
| **AI/ML Engineer** | **RAGHAVI NANDANA Y** | LangGraph agents, LLM prompt design, lead scoring model, outreach generation, summarization, Gemini/Ollama cascade | Modules 2, 3, 4, 5, 6 (AI layer) |
| **Frontend Developer** | **PRIYADARSHINI J** | Streamlit UI, Dashboard & Pipeline Board, Light/Dark CSS theming, session state, client-side API integration | Modules 1–6 UI & Dashboard |
| **QA / Test Engineer** | **Ekansh Agnihotri** | Test case design, functional & integration testing, 16-viewport responsive audit, UAT & accuracy validation | All modules (testing & UAT) |

---

## 3. Milestone-by-Milestone Progression (From Scratch to M4)

### Milestone 1 — Foundation, Lead Management & Company Intelligence
- Designed the initial relational schema in `db/models.py` and `alembic/versions/0001_initial_schema.py` (`leads`, `company_insights`, `lead_scores`, `outreach_drafts`, `activities`, `import_batches`, `agent_runs`, etc.).
- Implemented single lead CRUD (`Add Lead`, `Leads` directory, profile editing, status transitions) and **atomic all-or-nothing CSV bulk import** (`Import CSV`) with duplicate detection (`uq_leads_email_normalized`, `uq_leads_company_contact_without_email`).
- Built the LangGraph company analysis workflow (`api/agent_graph.py`, `api/analysis.py`) and Qualification Score (`0–100`, Grades `A/B/C`).

### Milestone 2 — Outreach Generation & Sales-Readiness Scoring
- Added `alembic/versions/0002_milestone2_recommendations.py` to persist next-best-action recommendations alongside lead scores.
- Implemented the **Enterprise Sales-Readiness Index (`0–100`)** across 4 equal 25-point dimensions (`Fit`, `Engagement`, `Intent`, `Decision Readiness`) and 3 velocity tiers (`Tier 1 >= 70`, `Tier 2 40–69`, `Tier 3 < 40`).
- Built the **Outreach** module (`api/outreach.py`, `ui/pages/outreach.py`) for generating, editing, downloading, and exporting (`Gmail`, `mailto:`) personalized emails and direct messages, plus sales activity logging.

### Milestone 3 — Conversation Intelligence & CRM Synchronization
- Added `alembic/versions/0003_milestone3_conversations_crm.py` for `conversation_summaries` and `crm_sync_logs`.
- Implemented transcript summarization (`api/conversations.py`) extracting `summary`, `key_points[]`, and `action_items[]` while discarding raw transcripts.
- Built **Salesforce** and **HubSpot** CRM adapters (`api/crm.py`) supporting contact upsert, task/activity logging, status/lifecycle mapping, and explicit error reporting (e.g., `CRM_AUTH_FAILED`) without masking failures.

### Milestone 4 — End-to-End Integration, Analytics Dashboard, Docker, Gemini Cascade & UI Redesign
- **Database (`0004_milestone4_sales_analytics.py`):** Added `estimated_value` to `leads` and created the `sales_analytics` table for historical snapshot persistence.
- **Codebase Modularization:** Split monolithic `main.py` into `api/routes/` (`leads.py`, `outreach.py`, `conversations.py`, `crm.py`, `analytics.py`) and `app.py` into `ui/pages/` (`dashboard.py`, `leads.py`, `outreach.py`, `conversations.py`).
- **Analytics & Dashboard (`api/analytics.py`, `ui/pages/dashboard.py`):** Implemented live KPIs (`Conversion Rate`, `Pipeline Value`, `Avg Response Time`, `Avg Sales Cycle`), 2x2 interactive Altair charts, a 5-column Kanban Pipeline Board with `_pending_navigation` jump links, and prioritized Follow-up Recommendations.
- **Multi-Provider AI Cascade (`api/ai_provider_factory.py`, `api/model_provider.py`, `api/provider_cascade.py`):** Added configurable sequential fallback across `google` (Gemini `gemini-3.5-flash-lite`), `xai`, and local `ollama` (`llama3.2:latest`).
- **Full Light & Dark UI Redesign (`ui/styles.css`, `ui/styles.py`, `ui/components.py`):** Redesigned every page (Sidebar, Dashboard, Pipeline Board, Leads, Add Lead, Import CSV, Outreach Composer & AI Email Generator, Conversations) with consistent Light and Dark theme support.
- **Full Docker Containerization (`Dockerfile`, `compose.yaml`):** Orchestrated `postgres` (`postgres:16-alpine`), `backend` (FastAPI + Alembic), and `frontend` (Streamlit) on `127.0.0.1`.

---

## 4. System Architecture

```text
User Browser (http://127.0.0.1:8501)
   │
   ▼
Streamlit Frontend Container (salesgenie-frontend-1)
   ├── app.py (Sidebar Shell, Light/Dark Theme Toggle, Navigation)
   ├── ui/pages/dashboard.py (KPIs, 2x2 Charts, Kanban Pipeline, Recommendations)
   ├── ui/pages/leads.py (Leads Directory, Add Lead, Import CSV, Company Insights)
   ├── ui/pages/outreach.py (Readiness Ring, Strategy Cards, AI Email Generator)
   └── ui/pages/conversations.py (Transcript Summarizer, CRM Sync, Activity Timeline)
   │  HTTP (internal Docker network: http://backend:8001)
   ▼
FastAPI Backend Container (salesgenie-backend-1, host port 127.0.0.1:8001)
   ├── api/routes/ (leads, outreach, conversations, crm, analytics)
   ├── api/ai_provider_factory.py & api/provider_cascade.py
   │      ├── 1st: Google Gemini (generativelanguage.googleapis.com, gemini-3.5-flash-lite)
   │      ├── 2nd: xAI Grok (api.x.ai, optional when XAI_API_KEY set)
   │      └── 3rd: Local Ollama (host.docker.internal:11434, llama3.2:latest)
   ├── api/crm.py (Salesforce REST API & HubSpot API)
   └── api/scoring.py & api/analytics.py
   │  SQLAlchemy + Alembic
   ▼
PostgreSQL 16 Container (salesgenie-postgres-1, host port 127.0.0.1:5432)
```

---

## 5. Database Schema & Migrations

### Alembic Migration Chain (`alembic/versions/`)
1. `0001_initial_schema.py` — Core lead, insight, score, outreach, activity, import, and agent tables.
2. `0002_milestone2_recommendations.py` — Persisted next-best-action recommendations with lead scores.
3. `0003_milestone3_conversations_crm.py` — Conversation summaries & CRM sync audit logs.
4. `0004_milestone4_sales_analytics.py` — Added `leads.estimated_value` and `sales_analytics` snapshot table.

### Database Tables (`db/models.py`)
1. `leads` — Core prospect profile, contact details, `lead_status`, `estimated_value`, timestamps.
2. `company_insights` — AI-generated company `summary`, `potential_needs`, `opportunities` linked to `lead_id`.
3. `lead_scores` — Qualification & Sales-Readiness scores, breakdowns, and recommendations.
4. `outreach_drafts` — Saved AI-generated & human-edited email/message drafts.
5. `activities` — Logged sales touchpoints (`call`, `email`, `meeting`, `reply`, `note`).
6. `conversation_summaries` — Structured `summary`, `key_points[]`, `action_items[]` (no raw transcripts).
7. `crm_sync_logs` — Salesforce/HubSpot sync outcomes and external IDs without credentials.
8. `import_batches` — Metadata and validation outcomes for atomic CSV bulk imports.
9. `agent_runs` — Execution tracking for LangGraph agent runs.
10. `sales_analytics` — Saved point-in-time KPI snapshots (`conversion_rate`, `pipeline_value`, `avg_response_time_hours`, `avg_sales_cycle_days`, `stage_breakdown`, `follow_up_recommendations`).

---

## 6. Scoring Rubrics & Analytics KPI Formulas

### Qualification Score (`0–100`) — `api/scoring.py`
- `industry_provided` (`+15`) + `contact_identified` (`+15`) + `email_available` (`+15`) + `phone_available` (`+10`) + `analysis_summary_available` (`+10`) + `potential_needs_identified` (`+15`) + `opportunities_identified` (`+20`).
- **Grades:** `>= 80` Grade A | `50–79` Grade B | `< 50` Grade C.

### Enterprise Sales-Readiness Index (`0–100`) — `api/scoring.py`
- **Fit (`0–25`):** `10` (industry) + `15` (AI opportunities).
- **Engagement (`0–25`):** `min(recent_activity_count, 4) * 5` + `5` (if status is not `New`/`Lost`).
- **Intent (`0–25`):** `15` (AI needs) + `5` (AI opportunities) + `5` (conversation summary exists).
- **Decision Readiness (`0–25`):** `5` (contact) + `5` (email) + `5` (phone) + stage weight (`New: 0`, `Contacted: 3`, `Qualified: 6`, `Proposal: 8`, `Won: 10`, `Lost: 0`).
- **Tiers:** `>= 70` Tier 1 (High Velocity) | `40–69` Tier 2 (Active Pipeline) | `< 40` Tier 3 (Early Nurture).

### Dashboard KPI Formulas — `api/analytics.py`
- **Conversion Rate (%):** `round((won_leads / total_leads) * 100, 1)` (`0.0` if `total_leads == 0`).
- **Pipeline Value ($):** Sum of `estimated_value` across leads where `lead_status != "Lost"` and `estimated_value` is not null.
- **Avg Response Time (hours):** Mean `(first_activity.occurred_at - lead.created_at) / 3600` for leads with valid activities (`delta_sec >= 0`).
- **Avg Sales Cycle (days):** Mean `max(0, (lead.updated_at - lead.created_at) / 86400)` for `Won` leads.

---

## 7. AI Provider Configuration (Gemini + Ollama)

Configured in `.env` (see `.env.example`):
```env
AI_PROVIDER_ORDER=google,ollama
GOOGLE_API_KEY=<your-google-ai-studio-key>
GOOGLE_AI_MODEL=gemini-3.5-flash-lite
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2:latest
```
- **Primary:** Google Gemini (`gemini-3.5-flash-lite`) via `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions` (verified live `HTTP 200`).
- **Fallback:** Local Ollama (`llama3.2:latest`) if a hosted provider fails or is unreachable.

---

## 8. Verification, CI/CD & Quality Assurance

- **Automated Tests Passing:**
  - `db/tests/test_schema.py`, `db/tests/test_analysis_provider.py`, `db/tests/test_outreach_provider.py`, `db/tests/test_ai_provider_cascade.py`: **28 passed in 4.88s**.
  - `tests/unit`, `tests/api`, `tests/integration`: **15 passed in 0.39s**.
  - PostgreSQL 16 parity (`db/tests/test_postgres.py`): **1 passed** against `salesgenie-postgres-1`.
- **GitHub Actions CI/CD (`.github/workflows/database-migrations.yml`):**
  - Runs `alembic upgrade head`, `alembic check`, `pytest db/tests -q`, and `alembic downgrade base` on both **SQLite** and **PostgreSQL 16**.
  - Verified **2 / 2 checks green** on `main` (`a82ff87`).
- **Playwright UI & Responsive Audit:**
  - 16-viewport responsive audit (`320px` mobile to `1920px` desktop) via `tests/qa_final/run_responsive_16_audit.py`.
  - Light & Dark theme verification across all 6 modules with **0 page/console exceptions**.
- **Performance & Security Notes:**
  - Analytics Summary API runs in `< 1.00s`.
  - Local CPU Ollama inference (`38.18s` analysis / `86.70s` outreach) is documented as a CPU hardware bottleneck; hosted Gemini (`gemini-3.5-flash-lite`) resolves interactive latency.
  - Authentication/RBAC is disabled in local development mode (`127.0.0.1`-only bindings) and documented as a pre-production requirement before any public deployment.

---

## 9. Key Deliverables & Artifacts

- **Presentation Deck:** `ppt/SalesGenie_Milestone_4_Deck.pptx` (14 slides with role breakdown and project screenshots)
- **Milestone 4 Reports:** `reports/Milestone_4_Report.md`, `reports/Milestone_4_UAT_and_Regression_Report.md`, `reports/SALES_GENIE_COMPREHENSIVE_QA.md`
- **Google Cascade Report:** `docs/GOOGLE_MODEL_CASCADE_INTEGRATION_REPORT.md`
- **Design & Product Specs:** `DESIGN.md`, `PRODUCT.md`
