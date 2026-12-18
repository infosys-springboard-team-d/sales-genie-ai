# PRO-03 — Backlog Features & Polish: Scope Decision (Day 46)

- **Task ID:** `PRO-03` (Day 46 — *Backlog Features and Polish*)
- **Activity:** Decide which backlog items are in or out of scope
- **Expected Output:** Scope decision
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master (Team-D)
- **Mentor:** **JAYASRI V** (Infosys Springboard Mentor)

---

## 1. Scope Decision Criteria
With final regression (`Day 49`) and final evaluation (`Day 50`) approaching, backlog items were evaluated on three criteria:
1. **Evaluation & Demo Impact:** Does it close a critical QA/security gap or fix a visible demo UX issue?
2. **Regression Risk:** Can it be verified cleanly without destabilizing `api/routes/*`, `db/models.py`, or existing tests?
3. **Alignment with SRS:** Is it required for Milestones 1–4 closure?

---

## 2. Final Scope Decision Matrix

| Backlog Item | Decision | Rationale |
| :--- | :---: | :--- |
| **Argon2id Auth + Admin Approval (`0005_users_auth`)** | **IN SCOPE (Completed)** | Closed critical QA security gap (`FINAL_QA_REPORT.md`); protects workspace routes |
| **Dark SaaS Auth Centering & Input Text Fix** | **IN SCOPE (Completed)** | High-visibility first screen for live demo; CSS-only fix (`ui/styles.css`) with zero backend risk |
| **Dark Mode `Save activity` / `Save edits` & `st.code` Polish** | **IN SCOPE (Completed)** | Eliminated white-on-white unreadable buttons during Outreach live demo |
| **Gemini `3.5-flash-lite` + Ollama Cascade Verification** | **IN SCOPE (Completed)** | Guarantees fast, reliable AI responses with offline fallback |
| **Repository Cleanup (`README.md`, `DEVOPS/`, remove unused root `.md`/`styles.css`)** | **IN SCOPE (Completed)** | Improves GitHub maintainability and mentor review clarity |
| **Automated Salesforce OAuth `refresh_token` Exchange** | **OUT OF SCOPE (Deferred)** | Manual `.env` + `sf` CLI refresh + 1440-min session timeout is sufficient for demo; avoids auth code churn |
| **Multi-Tenant Organization Isolation** | **OUT OF SCOPE (Deferred)** | Single shared workspace (`admin`/`member`) satisfies M1–M4 SRS requirements |
| **Direct Automated SMTP Email Dispatch** | **OUT OF SCOPE (By Design)** | Human-in-the-loop safety rule requires rep review and `mailto`/Gmail export |
| **ML-Calibrated Conversion Probability Model** | **OUT OF SCOPE (Deferred)** | Explainable 4x25 heuristic Readiness Score (`Fit`, `Engagement`, `Intent`, `Readiness`) meets M2 transparency goals |

---

## 3. Tracker Entry (`PRO-03`)
- **Intern Name:** `PARVATHRAJ B` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Finalized Day 46 scope lock: prioritized Auth/RBAC, Dark UI contrast fixes, Gemini cascade & repo cleanup into release; deferred multi-tenancy, OAuth auto-rotation, and ML scoring to post-internship roadmap.`
