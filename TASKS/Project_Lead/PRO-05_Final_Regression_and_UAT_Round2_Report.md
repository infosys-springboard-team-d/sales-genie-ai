# PRO-05 — Final Regression & UAT Round 2 Report (Day 49)

- **Task ID:** `PRO-05` (Day 49 — *Final Regression and UAT Round 2*)
- **Activity:** Compile UAT round 2 data: user count, scores, calculation, lowest-rated items
- **Expected Output:** UAT report
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master (Team-D)
- **Mentor:** **JAYASRI V** (Infosys Springboard Mentor)

---

## 1. Final Automated Regression Verification

| Suite / Audit | Scope | Result | Key Metrics |
| :--- | :--- | :---: | :--- |
| **Pytest Unit / API / Integration** | `tests/unit`, `tests/api`, `tests/integration`, `db/tests` | **PASS** | `35 passed` in `8.49s`, **`75%` coverage** (`db/models.py` 100%, `api/scoring.py` 96%, `api/schemas.py` 93%) |
| **Security & Injection Suite (`QA-03`)** | Auth RBAC, SQLi/XSS payload rejection (`tests/api/test_auth.py`, `test_api_and_security.py`) | **PASS** | Protected endpoints reject unauthenticated & non-admin requests (`401`/`403`) |
| **Playwright E2E Workflows** | `tests/qa_final/run_playwright_workflows_and_search.py` | **PASS** | `11 / 11` workflows passed, `0` console/page errors |
| **Playwright Responsive & A11y** | `tests/qa_final/run_responsive_16_audit.py` (`320px`–`1920px`) | **PASS** | `16 / 16` viewports passed, `0px` horizontal overflow |
| **GitHub Actions CI Parity** | `.github/workflows/database-migrations.yml` | **PASS** | `2 / 2` jobs green (`sqlite` + `postgres:16-alpine`) |
| **Staging Load & Burst (`DEV-02`)** | Locust (`10`/`25`/`50` users) + 10-worker Docker burst | **PASS** | `15,042` Locust reqs (`p95 = 54 ms` at 50 users, `0` fails) + `200` burst reqs (`p95 = 80.7–470.7 ms`, `0` fails) |

---

## 2. UAT Round 2 Evaluation Data

### 2.1 Participants & Scoring Formula
- **Total Evaluators (`User Count`):** `5` Team-D internal UAT evaluators + Mentor live walkthrough verification (`N = 5` scored evaluators across `6` end-to-end scenarios `UAT-01`–`UAT-06`).
- **Rating Scale:** `1` (Poor) to `5` (Excellent) per scenario.
- **Calculation Method:**
  $$\text{Scenario Average} = \frac{\sum \text{Evaluator Ratings}}{N}, \qquad \text{Overall UAT \%} = \frac{\sum \text{All Ratings}}{N \times 6 \times 5} \times 100$$

### 2.2 UAT Round 2 Score Breakdown

| Scenario | Workflow Evaluated | R1 | R2 | R3 | R4 | R5 | Sum (/25) | Avg (/5) | Status |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :---: | :---: | :---: |
| **`UAT-01`** | Auth (`Sign in`, `Request access`, Admin Approval) | 5 | 5 | 5 | 4 | 5 | `24` | **`4.8`** | **PASS** |
| **`UAT-02`** | Lead Intake (`Add Lead` + Atomic All-or-Nothing CSV) | 5 | 5 | 4 | 5 | 5 | `24` | **`4.8`** | **PASS** |
| **`UAT-03`** | AI Company Intelligence (`LangGraph` + `Gemini 3.5`) | 5 | 4 | 5 | 5 | 4 | `23` | **`4.6`** | **PASS** |
| **`UAT-04`** | Readiness Scoring (`0–100`) & Outreach Composer | 4 | 5 | 5 | 4 | 5 | `23` | **`4.6`** | **PASS** |
| **`UAT-05`** | Conversations Summarizer & Salesforce/HubSpot Sync | 4 | 4 | 4 | 5 | 4 | `21` | **`4.2`** | **PASS** |
| **`UAT-06`** | Dashboard KPIs, 2x2 Altair Charts, Kanban & Snapshots | 5 | 5 | 5 | 4 | 5 | `24` | **`4.8`** | **PASS** |
| **Total** | **All 6 End-to-End Modules** | — | — | — | — | — | **`139 / 150`** | **`4.63 / 5.0`** | **`92.7%`** |

---

## 3. Lowest-Rated Items & Follow-Up Actions
1. **Lowest-Rated Item — `UAT-05` (`4.2 / 5.0`):**
   - **Feedback:** Salesforce OAuth access tokens expire periodically (`CRM_AUTH_FAILED`) requiring manual `.env` refresh, and HubSpot syncs Contact + completed `Activity` Tasks (`/crm/v3/objects/tasks`) rather than creating separate HubSpot Notes for `ConversationSummary` action items.
   - **Action Taken:** Extended Salesforce Connected App Session Timeout to `1440` minutes, verified `sf` CLI refresh workflow (`200 OK`), and documented automated `refresh_token` exchange + Note sync as post-internship enhancements.
2. **Resolved Pre-Demo Visual Friction (`UAT-01` & `UAT-04`):**
   - Fixed dark-on-dark typed text in Auth inputs (`-webkit-text-fill-color: #F8FAFC !important`) and white `Save activity` / `Save edits` form submit buttons in `ui/styles.css`.

---

## 4. Tracker Entry (`PRO-05`)
- **Intern Name:** `PARVATHRAJ B` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Compiled Day 49 regression & UAT Round 2: 35 pytest + 11 Playwright + 16 responsive + 2/2 CI green; UAT Round 2 (5 evaluators, 6 scenarios) scored 139/150 = 4.63/5.0 (92.7%); lowest item UAT-05 (4.2/5) due to manual SF token refresh.`
