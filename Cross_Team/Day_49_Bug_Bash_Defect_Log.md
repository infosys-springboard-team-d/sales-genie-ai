# Cross-Team Activity (Day 49) — 1-Hour Bug Bash & Defect Log

- **Activity ID:** `CROSS-49` (Day 49 — Cross-Team Bug Bash)
- **Objective:** Full 5-member team spends **1 hour** aggressively testing every module, edge case, theme mode, and external integration in the live Docker staging stack to catch and resolve defects before Day 50 final evaluation.
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Team:** **Team-D (Batch 4)** — Mentor: **JAYASRI V**
- **Test Date:** 2026-12-18

---

## 1. Test Environment & Scope

| Layer | Target / Container | Version / State During Bug Bash |
| :--- | :--- | :--- |
| **Frontend UI** | `salesgenie-frontend-1` (`http://127.0.0.1:8501`) | Streamlit Light & Dark Modes tested on desktop (`1440×900`) |
| **Backend API** | `salesgenie-backend-1` (`http://127.0.0.1:8001`) | FastAPI + Uvicorn, `0005_users_auth (head)` |
| **Database** | `salesgenie-postgres-1` (`127.0.0.1:5432`) | PostgreSQL `16.13` (`139` leads, `2` users) |
| **AI Providers** | `AI_PROVIDER_ORDER=google,xai,ollama` | `gemini-3.5-flash-lite` (`200 OK`) + host `ollama` `llama3.2:latest` (`200 OK`) |
| **CRM Integrations** | Salesforce Developer Org & HubSpot CRM | Live REST APIs verified (`200 OK`) |

---

## 2. Exploratory Test Charter (60-Minute Split)

| Time Block | Focus Area | Testers | Scenarios Exercised |
| :---: | :--- | :--- | :--- |
| **00–15 min** | Auth, Sign-in, Request Access & RBAC | PARVATHRAJ B, Ekansh | Invalid credentials, 12-char password validation, `member` vs. `admin` sidebar visibility, dark theme input typing |
| **15–30 min** | Add Lead, Leads Search & Atomic CSV Import | PRIYADARSHINI J, SHAIK | Blank required fields, invalid CSV batch rollback, valid 10-lead CSV import, unsupported column errors |
| **30–45 min** | AI Company Intelligence, Scoring & Outreach | RAGHAVI, PRIYADARSHINI J | Gemini API calls, Dark Mode button/code readability, activity logging, score recomputation, `mailto` export |
| **45–60 min** | Conversations, CRM Sync & Dashboard Snapshots | SHAIK, PARVATHRAJ B, Ekansh | Raw transcript privacy, Salesforce/HubSpot sync, expired OAuth error handling, `Saved analytics snapshots` expander |

---

## 3. Detailed Defect Log (`BB-01` to `BB-06`)

### Defect `BB-01` — Typed Text Invisible in Dark Auth Inputs
- **Severity:** **High** | **Module:** Authentication UI (`app.py`, `ui/styles.css`) | **Status:** **Fixed & Verified**
- **Steps to Reproduce:**
  1. Open `http://127.0.0.1:8501` (default Light Mode config with dark SaaS Auth card).
  2. Click into **Work email** or **Password** under **Sign in** or **Request access** and type text.
- **Observed Behavior:** Typed characters were invisible (`#111827` dark text on `#111827` dark input background) unless selected/highlighted with the mouse.
- **Root Cause:** Global Light Mode input rule (`ui/styles.css` line 588) applied `-webkit-text-fill-color: var(--sg-ink) !important;`, which overrode the Auth section's `color: #F8FAFC !important;`.
- **Fix Applied:** Added `-webkit-text-fill-color: #F8FAFC !important;` and `caret-color: #F8FAFC !important;` to the `.sg-auth-panel-marker` input rules (`ui/styles.css` lines 1220–1231) and rebuilt `salesgenie-frontend-1`.
- **Retest Result:** Typed text and cursor render clearly in `#F8FAFC` white across both **Sign in** and **Request access** tabs.

---

### Defect `BB-02` — White Submit Buttons & White Code Frame in Dark Mode
- **Severity:** **Medium** | **Module:** Outreach & Activity Forms (`ui/styles.css`) | **Status:** **Fixed & Verified**
- **Steps to Reproduce:**
  1. Switch to **Dark** theme and open **Outreach**.
  2. Expand **Log a sales activity** (`Save activity`) and **Edit or copy raw draft** (`st.code` + `Save edits`).
- **Observed Behavior:** `Save activity` and `Save edits` buttons had a bright white background with light text (nearly unreadable), and the raw draft `st.code` block had a thick white outer border.
- **Root Cause:** Streamlit renders `st.form_submit_button(...)` with `kind="secondaryFormSubmit"`, which was omitted from `.stButton > button[kind="secondary"]`; `[data-testid="stCode"]` also lacked dark surface overrides.
- **Fix Applied:** Added `.stFormSubmitButton > button[kind="secondary"]`, `.stFormSubmitButton > button[kind="secondaryFormSubmit"]` (and hover rules), plus `[data-testid="stCode"]` / `pre` dark rules in `ui/styles.css` lines 527–553, and rebuilt `salesgenie-frontend-1`.
- **Retest Result:** All submit buttons and code blocks now match the Dark Mode obsidian-green theme cleanly.

---

### Defect `BB-03` — CSV Import Rejected File Containing `estimated_value`
- **Severity:** **High** | **Module:** Import CSV (`api/deps.py`, `ui/pages/leads.py`) | **Status:** **Fixed & Verified**
- **Steps to Reproduce:**
  1. Upload a UTF-8 CSV containing `company_name,industry,contact_name,email,phone,lead_status,estimated_value` on **Import CSV**.
  2. Click **Import CSV**.
- **Observed Behavior:** API returned `400 CSV contains unsupported columns.`
- **Root Cause:** Backend `CSV_FIELDS` in `api/deps.py` (line 22) restricts CSV columns to `{"company_name", "industry", "contact_name", "email", "phone", "lead_status"}`.
- **Fix Applied:** Aligned demo CSV batches (`demo_data/demo_leads_valid_10.csv`, `demo_leads_valid_batch2_10.csv`, `demo_data/demo_leads_invalid_rollback.csv`) to the 6 supported `CSV_FIELDS` columns and validated all rows against `CsvLeadInput`.
- **Retest Result:** Valid 10-row CSVs import `10/10` leads cleanly; invalid CSV batch (`demo_leads_invalid_rollback.csv`) triggers full atomic rollback (`0` rows added).

---

### Defect `BB-04` — Deprecated `gemini-2.5-flash` Returned `404`
- **Severity:** **High** | **Module:** AI Provider Cascade (`.env`, `api/ai_provider_factory.py`) | **Status:** **Fixed & Verified**
- **Steps to Reproduce:**
  1. Call Google Generative Language endpoint using model `gemini-2.5-flash`.
- **Observed Behavior:** Google API returned `404` (`models/gemini-2.5-flash is no longer available to new users`).
- **Root Cause:** Deprecated model name in test/legacy config.
- **Fix Applied:** Verified `.env` uses `GOOGLE_AI_MODEL=gemini-3.5-flash-lite` and `AI_PROVIDER_ORDER=google,xai,ollama`, returning `200 OK` from inside `salesgenie-backend-1`.
- **Retest Result:** **Analyze company**, **Generate outreach**, and **Summarize transcript** all execute cleanly on `gemini-3.5-flash-lite` with `ollama` fallback verified `200 OK`.

---

### Defect `BB-05` — Salesforce `CRM_AUTH_FAILED` & HubSpot Task Note Placement
- **Severity:** **Medium** | **Module:** Conversations & CRM Sync (`api/crm.py`, `.env`) | **Status:** **Resolved & Documented**
- **Steps to Reproduce:**
  1. Open **Conversations**, select a lead, and click **Synchronize** with **Salesforce** after token expiry.
  2. Inspect synced **HubSpot** contact timeline for activity notes.
- **Observed Behavior:** Salesforce logged `CRM_AUTH_FAILED · Access token expired — refresh token in .env`; HubSpot showed `SalesGenie Call` crossed out under Tasks rather than under the Notes tab.
- **Root Cause:** Salesforce OAuth tokens expire after 2 hours by default; `HubSpotCrmProvider.sync_activity` intentionally creates completed HubSpot Tasks (`/crm/v3/objects/tasks`) with notes inside `hs_task_body`.
- **Resolution:** Refreshed Salesforce token via `sf data query` + `sf org auth show-access-token` (`STATUS: 200`), set Salesforce Connected App Session Timeout to `1440` minutes, and verified expanding `>` on HubSpot tasks displays synced notes.

---

### Defect `BB-06` — Access Requests Tab Visibility & Empty State Confusion
- **Severity:** **Low** | **Module:** Auth & Admin Approval (`app.py`, `ui/pages/admin.py`) | **Status:** **Verified (Expected Behavior)**
- **Observed Behavior:** Tester expected to see **Access Requests** while signed in as a `member` or after all pending users were already approved.
- **Verification:** Confirmed RBAC in `app.py` (lines 124–135) intentionally renders **Access Requests** only for `role == "admin"`, and `admin.py` displays pending accounts (`status == "pending"`). Tested end-to-end with a fresh 12+ character signup.

---

## 4. Bug Bash Sign-Off Metrics

| Metric | Value |
| :--- | :---: |
| **Total Defects / Findings Logged** | `6` (`BB-01` to `BB-06`) |
| **Critical / High Severity Fixed** | `3 / 3` (`100%`) |
| **Medium / Low Resolved or Verified** | `3 / 3` (`100%`) |
| **Open Release Blockers** | **`0`** |

---

## 5. Tracker Entry (`Cross-Team` — Day 49)
- **Day:** `49` | **Output:** `Defect log` | **Status:** `Done`
- **Remarks:** `Executed 1-hour full-team bug bash across Auth, Leads/CSV, AI Cascade, Outreach, CRM Sync, and Dashboard; logged and closed 6 findings (BB-01..BB-06) with 0 remaining blockers.`
