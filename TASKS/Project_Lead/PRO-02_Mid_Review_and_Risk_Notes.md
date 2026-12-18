# PRO-02 — Mid-Review & Buffer Notes (Day 45)

- **Task ID:** `PRO-02` (Day 45 — *Mid-Review and Buffer*)
- **Activity:** Hold a mid-review: progress, blockers, risks
- **Expected Output:** Review notes
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master (Team-D)
- **Mentor:** **JAYASRI V** (Infosys Springboard Mentor)

---

## 1. Progress Status at Mid-Review
- **Completed:**
  - All 6 application modules (`Dashboard`, `Leads`, `Add Lead`, `Import CSV`, `Outreach`, `Conversations`) integrated across Streamlit (`8501`), FastAPI (`8001`), and PostgreSQL 16 (`5432`).
  - Authentication & RBAC migration (`0005_users_and_auth_sessions.py`) with Argon2id password hashing, 12h bearer sessions, and admin **Access Requests** approval workflow.
  - Security & Performance audits (`DEV-01`, `DEV-02`, `DEV-03`, `DEV-04`).
- **Polish Items Active During Buffer:**
  - Dark SaaS authentication UI centering and input text visibility.
  - Dark Mode contrast on `st.form_submit_button` and `st.code` blocks.
  - Live verification of Gemini `gemini-3.5-flash-lite` and Salesforce/HubSpot CRM tokens.

---

## 2. Blockers Identified & Resolved

| Blocker | Root Cause | Resolution Applied |
| :--- | :--- | :--- |
| **Auth input text invisible on dark background** | Global Light Mode rule (`-webkit-text-fill-color: var(--sg-ink)`) overrode dark auth input color | Added `-webkit-text-fill-color: #F8FAFC !important` & `caret-color: #F8FAFC !important` in `ui/styles.css` |
| **White `Save activity` / `Save edits` buttons in Dark Mode** | `st.form_submit_button` uses `kind="secondaryFormSubmit"`, omitted from secondary button CSS | Added `.stFormSubmitButton > button[kind="secondaryFormSubmit"]` and `[data-testid="stCode"]` dark rules |
| **Valid CSV rejected with `unsupported columns`** | Backend `CSV_FIELDS` in `api/deps.py` allows 6 columns (excludes `estimated_value`) | Updated demo CSV batches to match the 6 allowed columns and validated 10/10 rows |
| **Gemini `gemini-2.5-flash` returned `404`** | Model deprecated for new users by Google | Verified `GOOGLE_AI_MODEL=gemini-3.5-flash-lite` returning `200 OK` |
| **Salesforce sync failed (`CRM_AUTH_FAILED`)** | Short-lived Salesforce OAuth access token expired | Refreshed live token via `sf` CLI (`STATUS: 200`) and set Connected App Session Timeout to `1440` min |

---

## 3. Risk Register & Mitigations

| Risk ID | Risk Description | Likelihood | Impact | Mitigation |
| :---: | :--- | :---: | :---: | :--- |
| **R-01** | Salesforce OAuth token expires before mentor demo | Medium | Medium | Refresh via `sf data query` + `sf org auth show-access-token` right before demo; HubSpot Private App token active as secondary CRM |
| **R-02** | Cloud Gemini rate limit or network failure during demo | Low | High | `AI_PROVIDER_ORDER=google,xai,ollama` automatically falls back to host Ollama (`llama3.2:latest`) |
| **R-03** | Database regression on schema/seed changes | Low | High | Dual `sqlite` + `postgres` GitHub Actions CI + verified `pg_dump` / Alembic rollback drills |

---

## 4. Tracker Entry (`PRO-02`)
- **Intern Name:** `PARVATHRAJ B` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Completed Day 45 mid-review: documented M1-M4 + Auth progress, resolved 5 UI/CSV/AI/CRM blockers, and established mitigations for OAuth expiry and LLM fallback.`
