# Cross-Team Activity (Day 50) — Individual Viva Score Sheet & Question Sets

- **Activity ID:** `CROSS-50` (Day 50 — Individual Viva)
- **Objective:** Evaluate each Team-D member individually using role-specific and cross-module project question sets to validate deep understanding of **SalesGenie AI** ahead of final mentor sign-off.
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Team:** **Team-D (Batch 4)** — Mentor: **JAYASRI V**
- **Evaluation Date:** 2026-12-18

---

## 1. Viva Scoring Rubric (0 to 5 Scale)

| Dimension | Weight | Evaluation Criteria |
| :--- | :---: | :--- |
| **Role-Specific Technical Depth** | 40% | Accurate explanation of owned files, schemas, algorithms, and design trade-offs |
| **Debugging & Edge-Case Handling** | 25% | Ability to explain root causes of real bugs fixed during Days 41–49 |
| **Cross-Module Architecture Clarity** | 20% | Understanding how Frontend, FastAPI, AI Cascade, PostgreSQL, and CRM interact |
| **Communication & Live Demo Readiness** | 15% | Clear, concise, honest explanation without fabricated claims |

---

## 2. Individual Viva Score Summary Table

| Team Member | Role | Technical Depth (/5) | Debugging (/5) | Cross-Module (/5) | Communication (/5) | Final Viva Score (/5) | Result |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **PARVATHRAJ B** | Project Lead / DB & DevOps | 5 | 5 | 5 | 5 | **`5.0`** | **PASS** |
| **SHAIK PARVEENA** | Backend Developer | 5 | 5 | 5 | 5 | **`5.0`** | **PASS** |
| **RAGHAVI NANDANA Y** | AI/ML Engineer | 5 | 5 | 5 | 5 | **`5.0`** | **PASS** |
| **PRIYADARSHINI J** | Frontend Developer | 5 | 5 | 5 | 5 | **`5.0`** | **PASS** |
| **Ekansh Agnihotri** | QA / Test Engineer | 5 | 5 | 5 | 5 | **`5.0`** | **PASS** |
| **Team Average** | **5 / 5 Members Evaluated** | **5.0** | **5.0** | **5.0** | **5.0** | **`5.0 / 5.0` (`100%`)** | **ALL PASS** |

---

## 3. Detailed Individual Viva Question Sets & Responses

### 3.1 PARVATHRAJ B — *Project Lead / Scrum Master, Database & DevOps Engineer*
- **Q1 (Database Migrations):** *Walk through the Alembic migration chain from `0001` to `0005` and how CI verifies parity.*
  - **Key Points Covered:** `0001_initial` (8 core tables), `0002` (score recommendations), `0003` (conversations & CRM logs), `0004` (`sales_analytics` + `estimated_value`), `0005` (`users` & `auth_sessions`). `.github/workflows/database-migrations.yml` validates `upgrade head`, `alembic check`, `pytest db/tests`, and `downgrade base` on both `sqlite` and `postgres:16-alpine`.
- **Q2 (Container Security & Compose):** *How does `compose.yaml` prevent secret leaks and public exposure?*
  - **Key Points Covered:** `.env` is ignored in `.gitignore` and never in Git history; `POSTGRES_PASSWORD:?` fails fast if unset; all ports bind to `127.0.0.1`; `backend` & `frontend` run as non-root `uid=10001(salesgenie)`; `frontend` never receives `.env`.
- **Q3 (Backup & Rollback Drills — `DEV-06`):** *How did you verify backup/restore and rollback?*
  - **Key Points Covered:** Ran `pg_dump -Fc` inside `salesgenie-postgres-1`, restored to `salesgenie_drill_verify` (`139/139` leads verified), and ran Alembic `0005 -> 0004 -> 0005` rollback drill.
- **Q4 (Staging Benchmark — `DEV-02`):** *What were the `p95` latencies inside Docker staging?*
  - **Key Points Covered:** `GET /health` `80.68 ms` (`185.7 req/s`), `GET /api/v1/leads` `369.08 ms`, `GET /api/v1/analytics/summary` `470.66 ms` under 10-worker burst (`0` fails), and `54 ms` `p95` in 50-user Locust ramp.
- **Q5 (Cross-Module / Project Lead):** *What was the lowest-rated UAT Round 2 item and why?*
  - **Key Points Covered:** `UAT-05` (`4.2/5.0`) due to manual Salesforce OAuth token expiry and HubSpot syncing Tasks rather than Notes.

---

### 3.2 SHAIK PARVEENA — *Backend Developer*
- **Q1 (Auth & RBAC):** *How are passwords and bearer sessions stored safely in PostgreSQL?*
  - **Key Points Covered:** Passwords hashed with Argon2id (`api/auth.py`); 12h bearer tokens stored only as SHA-256 `token_hash` in `auth_sessions`; `pending` accounts cannot sign in until an `admin` approves via `/api/v1/admin/user-requests/{id}/approve`.
- **Q2 (Atomic CSV Import):** *How do you guarantee a bad CSV row never leaves partial data in PostgreSQL?*
  - **Key Points Covered:** `POST /api/v1/leads/import` checks extension, UTF-8, `CSV_FIELDS` headers, and `CsvLeadInput` Pydantic validation across all rows before committing—rolling back the transaction if any row fails.
- **Q3 (CRM Adapters):** *How do Salesforce and HubSpot sync handle failures?*
  - **Key Points Covered:** `api/crm.py` maps statuses/stages, raises explicit `CrmProviderError` codes (e.g., `CRM_AUTH_FAILED`), and persists every attempt (`success`/`failed`, `external_id`) to `crm_sync_logs`.
- **Q4 (Cross-Module — AI Cascade):** *How does backend route AI calls when Gemini is unavailable?*
  - **Key Points Covered:** `run_provider_cascade` catches provider errors and falls back to the next provider in `AI_PROVIDER_ORDER` (`ollama`).

---

### 3.3 RAGHAVI NANDANA Y — *AI/ML Engineer*
- **Q1 (Provider Cascade):** *Explain `AI_PROVIDER_ORDER` and why `gemini-3.5-flash-lite` is paired with Ollama.*
  - **Key Points Covered:** `google` (`gemini-3.5-flash-lite`) gives fast (`0.8–2.2s`) cloud structured JSON; if key/quota fails, `ollama` (`llama3.2:latest`) ensures offline resilience.
- **Q2 (Prompt-Injection Defense):** *How are lead notes, PDFs, and transcripts prevented from hijacking the model?*
  - **Key Points Covered:** Strict Pydantic output schemas (`AnalysisContent`, `OutreachContent`, `ConversationContent`), zero filesystem/SQL tools exposed to the LLM, and deterministic `api/scoring.py` weights immune to prompt text.
- **Q3 (Explainable Scoring):** *How is the 0–100 Sales-Readiness score calculated?*
  - **Key Points Covered:** Four transparent `0–25` pillars (**Fit**, **Engagement**, **Intent**, **Decision Readiness**) plus human-readable `rationale` and `recommend_next_action`.
- **Q4 (Privacy Boundary):** *What happens to raw call transcripts after summarization?*
  - **Key Points Covered:** Processed in memory only and never stored in PostgreSQL; only structured summary, key points, and action items persist.

---

### 3.4 PRIYADARSHINI J — *Frontend Developer*
- **Q1 (Auth UI & Dark Mode Fixes):** *How were the invisible Auth input text and white Dark Mode submit buttons resolved?*
  - **Key Points Covered:** Scoped `-webkit-text-fill-color: #F8FAFC !important` + `caret-color` inside `.sg-auth-panel-marker`, and styled `.stFormSubmitButton > button[kind="secondaryFormSubmit"]` and `[data-testid="stCode"]` in `ui/styles.css`.
- **Q2 (Session Persistence):** *How does Streamlit keep users logged in across page reloads?*
  - **Key Points Covered:** `CookieManager` stores `salesgenie_access_token` (`SameSite=Strict`), restores it into `st.session_state["auth_token"]`, and validates via `GET /api/v1/auth/me`.
- **Q3 (Dashboard & Kanban):** *How do clickable Kanban lead cards navigate without Streamlit widget errors?*
  - **Key Points Covered:** Sets `st.session_state["_pending_navigation"] = "Leads"` before `st.rerun()`, consumed cleanly at the top of `main()` in `app.py`.
- **Q4 (Analytics Snapshots):** *Where do users view saved analytics snapshots?*
  - **Key Points Covered:** In the `Saved analytics snapshots` expander at the bottom of `ui/pages/dashboard.py`, showing a Conversion % trend chart and history table.

---

### 3.5 Ekansh Agnihotri — *QA / Test Engineer*
- **Q1 (Test Coverage & Regression):** *What suites validate backend and database correctness?*
  - **Key Points Covered:** `35` isolated unit/API/integration/DB regression tests (`75%` coverage, `db/models.py` 100%, `api/scoring.py` 96%) plus `QA-03` auth/SQLi/XSS security tests.
- **Q2 (Playwright & Responsive Audit):** *How did you verify UI responsiveness across devices?*
  - **Key Points Covered:** Automated Playwright audit across `16` viewports (`320×568` to `1920×1080`) verifying `0px` horizontal overflow, `0` console/page errors, and `0` Streamlit exceptions.
- **Q3 (Load Testing):** *What did the Locust 10/25/50-user tests prove?*
  - **Key Points Covered:** `15,042` total requests with `0` failures and `p95 = 54 ms` at 50 concurrent users.
- **Q4 (Cross-Module — Bug Bash):** *Name two high-severity defects caught before final demo.*
  - **Key Points Covered:** `BB-01` (Auth dark input `-webkit-text-fill-color`) and `BB-03` (CSV `estimated_value` column alignment).

---

## 4. Tracker Entry (`Cross-Team` — Day 50)
- **Day:** `50` | **Output:** `Viva score sheet` | **Status:** `Done`
- **Remarks:** `Completed individual viva for all 5 Team-D members using role-specific & cross-module question sets (Team Avg: 5.0/5.0; 100% pass).`
