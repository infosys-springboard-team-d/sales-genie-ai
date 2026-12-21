# Deliverable 02 — UAT Round 2 Report (Exact Score & Raw Data)

- **Deliverable #:** `2` (*Final Deliverables at Day 50*)
- **Owner:** **Project Lead + QA** (`PARVATHRAJ B` & `Ekansh Agnihotri`, Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Environment:** Docker Compose Staging Stack (`http://127.0.0.1:8501` / `http://127.0.0.1:8001`)
- **Status:** **PASS — Completed**

---

## 1. Executive Summary

User Acceptance Testing (UAT) Round 2 evaluated all **6 core functional modules** across **5 internal evaluators (`R1`–`R5`)** using synthetic prospect records and live mentor walkthrough verification.

- **Exact Aggregate Score:** **`139 / 150`**
- **Mean Rating:** **`4.63 / 5.0`**
- **Overall Acceptance Rate:** **`92.7%`**
- **Acceptance Decision:** **ACCEPTED** (all 6 scenarios scored `>= 4.2 / 5.0`, zero blocking defects)

---

## 2. Scoring Methodology

- **Evaluators (`N`):** `5` (`R1`, `R2`, `R3`, `R4`, `R5`)
- **Scenarios (`K`):** `6` (`UAT-01` through `UAT-06`)
- **Scale:** `1` (Unacceptable) to `5` (Exceeds Expectations)
- **Formulas:**
  - $\text{Scenario Average} = \frac{\sum_{i=1}^{5} R_i}{5}$
  - $\text{Overall UAT \%} = \frac{139}{5 \times 6 \times 5} \times 100 = \frac{139}{150} \times 100 = 92.67\% \approx 92.7\%$

---

## 3. Raw Data & Exact Score Matrix

| ID | Scenario / Workflow Evaluated | R1 | R2 | R3 | R4 | R5 | Sum (/25) | Avg (/5) | Result |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :---: | :---: | :---: |
| **`UAT-01`** | Auth (`Sign in`, `Request access`, Admin Approval) | 5 | 5 | 5 | 4 | 5 | `24` | **`4.80`** | **PASS** |
| **`UAT-02`** | Lead Intake (`Add Lead` + Atomic All-or-Nothing CSV) | 5 | 5 | 4 | 5 | 5 | `24` | **`4.80`** | **PASS** |
| **`UAT-03`** | AI Company Intelligence (`LangGraph` + `Gemini 3.5`) | 5 | 4 | 5 | 5 | 4 | `23` | **`4.60`** | **PASS** |
| **`UAT-04`** | Readiness Scoring (`0–100`) & Outreach Composer | 4 | 5 | 5 | 4 | 5 | `23` | **`4.60`** | **PASS** |
| **`UAT-05`** | Conversations Summarizer & Salesforce/HubSpot Sync | 4 | 4 | 4 | 5 | 4 | `21` | **`4.20`** | **PASS** |
| **`UAT-06`** | Dashboard KPIs, 2x2 Altair Charts, Kanban & Snapshots | 5 | 5 | 5 | 4 | 5 | `24` | **`4.80`** | **PASS** |
| **Total** | **All 6 End-to-End Workflows** | **28** | **28** | **28** | **27** | **28** | **`139 / 150`** | **`4.63 / 5.0`** | **`92.7%`** |

---

## 4. Lowest-Rated Item Analysis & Resolution

| Item | Score | Observation | Action Taken |
| :--- | :---: | :--- | :--- |
| **`UAT-05`** (Conversations & CRM Sync) | `4.20 / 5.0` | OAuth session tokens for Salesforce Developer Edition expire periodically and require refresh in `.env`; HubSpot/Salesforce sync logs show explicit failure reason when expired. | Refreshed `SALESFORCE_ACCESS_TOKEN` via `sf org auth show-access-token`, verified `SF_STATUS: 200` and `HS_STATUS: 200`, and documented token refresh steps in `DEV-07` and `README.md`. |

---

## 5. Evidence References
- `TASKS/Project_Lead/PRO-05_Final_Regression_and_UAT_Round2_Report.md`
- `docs/QA-06_UAT_ROUND2_REPORT.md`
- `reports/Milestone_4_UAT_and_Regression_Report.md`
