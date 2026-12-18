# PRO-01 — Gap Audit, Kickoff & 10-Day Plan (Day 41)

- **Task ID:** `PRO-01` (Day 41 — *Gap Audit and Planning*)
- **Activity:** Run kickoff, assign owners, set daily stand-ups
- **Expected Output:** 10-day plan
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master (Team-D)
- **Mentor:** **JAYASRI V** (Infosys Springboard Mentor)
- **Repository:** `infosys-springboard-team-d/sales-genie-ai`

---

## 1. Kickoff & Team-D Ownership Matrix

| Team Member | Role | Assigned Modules & Days 41–50 Deliverables |
| :--- | :--- | :--- |
| **PARVATHRAJ B** | Project Lead / Scrum Master, Database & DevOps | Sprint governance (`PRO-01..06`), PostgreSQL 16 + Alembic (`0001–0005`), Docker Compose, CI/CD, Security (`DEV-01..07`) |
| **SHAIK PARVEENA** | Backend Developer | FastAPI `/api/v1/*` routes, Argon2id Auth & RBAC API, Salesforce & HubSpot CRM adapters, Pydantic v2 validation |
| **RAGHAVI NANDANA Y** | AI/ML Engineer | LangGraph company intelligence & outreach pipelines, Gemini 3.5 Flash Lite + Ollama (`llama3.2`) cascade, 0–100 Readiness Scoring |
| **PRIYADARSHINI J** | Frontend Developer | Streamlit multi-page UI (`Dashboard`, `Leads`, `Add Lead`, `Import CSV`, `Outreach`, `Conversations`), Auth screen, Light/Dark theme |
| **Ekansh Agnihotri** | QA / Test Engineer | Pytest unit/API/integration/security suites, Playwright E2E & 16-viewport responsive audits, Locust load tests (`QA-01..04`) |

---

## 2. Daily Stand-Up Cadence
- **Timing:** Daily 15-minute sync.
- **Format:**
  1. Completed since last stand-up
  2. Planned for today
  3. Blockers, dependencies, or environment issues (e.g., OAuth tokens, CI parity, UI contrast)

---

## 3. 10-Day Execution Plan (Days 41 to 50)

| Day | Task IDs | Theme | Key Activities & Target Outcomes |
| :---: | :--- | :--- | :--- |
| **41** | `PRO-01`, `DEV-01` | Gap Audit & Planning | Kickoff, role assignment, `.env` Git hygiene check, `compose.yaml` security checklist |
| **42** | `DEV-02` | Performance & Load Testing | Re-measure latency inside Docker staging stack (`10`-worker burst + Locust comparison) |
| **43** | `DEV-03` | Security Hardening | Verify non-root containers (`uid=10001`), `80/443` TLS proxy spec, Trivy scan plan |
| **44** | `DEV-04` | Integration & Failure Handling | Decide & document Ollama fallback placement in production (host vs. container) |
| **45** | `PRO-02` | Mid-Review & Buffer | Review progress, resolve blockers (Auth CSS, Dark Mode buttons, CSV schema, Gemini/SF) |
| **46** | `PRO-03` | Backlog Features & Polish | Lock final In-Scope vs. Out-of-Scope/Deferred decisions |
| **47** | `DEV-05`, `DEV-06` | Monitoring, CI/CD & Backup | Define GHCR build-test-push + health alerts; run live `pg_dump`/restore & Alembic rollback drills |
| **48** | `PRO-04`, `DEV-07` | Documentation & Knowledge Transfer | Cross-role module walkthroughs; finalize Deployment Guide & `.env.example` |
| **49** | `PRO-05` | Final Regression & UAT Round 2 | Compile regression metrics (`35+` tests, CI, Playwright) and UAT Round 2 scores |
| **50** | `PRO-06` | Final Demo, Evaluation & Closure | Live end-to-end demo (`127.0.0.1:8501`), 11-slide PPT, repo cleanup & closure sign-off |

---

## 4. Tracker Entry (`PRO-01`)
- **Intern Name:** `PARVATHRAJ B` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Ran Day 41 kickoff, assigned 5-role Team-D ownership, established daily 15-min stand-ups, and published the Days 41-50 execution plan.`
