# Deliverable 01 — Final Regression Report (On Staging)

- **Deliverable #:** `1` (*Final Deliverables at Day 50*)
- **Owner:** **QA** (`Ekansh Agnihotri` — QA / Test Engineer, Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Environment:** Isolated Docker Compose Staging Stack (`postgres:16-alpine` + `salesgenie-backend` + `salesgenie-frontend`)
- **Status:** **PASS — Completed**

---

## 1. Executive Summary

Final regression testing was executed against the containerized **SalesGenie AI** staging build (`compose.yaml`) covering backend unit/API/DB tests, Playwright end-to-end UI workflows, responsive viewport audits, and live service health checks.

The previously observed `ui/tests/test_lead_intelligence.py` badge-copy mismatch (`AI Generated · Unverified` vs `AI-generated · Unverified`) was fixed in `ui/components.py`, the Docker images were rebuilt, and the **entire 91-test regression suite passed with 0 failures and 0 skipped tests**.

---

## 2. Staging Build & Environment Configuration

| Component | Configuration | Port / Endpoint | Health Status |
| :--- | :--- | :--- | :--- |
| **Database** | `postgres:16-alpine` (PostgreSQL 16.16) | `127.0.0.1:5432` (isolated staging `25436`) | **Healthy** |
| **Backend API** | FastAPI + Uvicorn + Alembic (`0005_users_auth`) | `127.0.0.1:8001` (`/health` → `{"status":"ok"}`) | **Healthy** |
| **Frontend UI** | Streamlit Web Workspace | `127.0.0.1:8501` (`/_stcore/health` → `ok`) | **Healthy** |

---

## 3. Regression Test Results

### 3.1 Full 91-Test Automated Regression Suite (`QA-05` Round 2)
Executed inside the rebuilt `salesgenie-backend` container with PostgreSQL integration enabled:

| Result | Count |
| :--- | ---: |
| **Passed** | **91** |
| **Failed** | **0** |
| **Skipped** | **0** |

### 3.2 Defect Resolved Before Sign-Off
| Test Case | Expected | Actual (After Fix) | Status |
| :--- | :--- | :--- | :--- |
| `ui/tests/test_lead_intelligence.py::test_saved_analysis_shows_unscored_estimate_without_zero_score` | Rendered markup contains `AI-generated · Unverified` | Rendered markup contains `AI-generated · Unverified` | **PASS** |

### 3.3 End-to-End UI, Responsive & Live Integration Checks
| Verification Suite | Scope | Result |
| :--- | :--- | :--- |
| **Playwright E2E Workflows** (`tests/qa_final/run_playwright_workflows_and_search.py`) | Login, Lead CRUD, CSV Import, Intelligence, Outreach, Conversations, CRM Sync, Dashboard | **11 / 11 passed** (`0` console/page errors) |
| **Playwright Responsive Audit** (`tests/qa_final/run_responsive_16_audit.py`) | `320px` – `1920px` across Light & Dark themes | **16 / 16 passed** (`0px` horizontal overflow) |
| **Live Container & Integration Check (Day 50)** | `docker compose ps`, `GET /health`, `GET /_stcore/health`, `POST /api/v1/auth/login`, Gemini `200`, Salesforce `200`, HubSpot `200` | **PASS** (`20` leads verified via API) |

---

## 4. Evidence References
- `docs/QA-05_FINAL_REGRESSION_REPORT.md`
- `reports/Milestone_4_UAT_and_Regression_Report.md`
- `tests/qa_final/reports/FINAL_QA_REPORT.md`
