# Deliverable 04 — RBAC Matrix & Security Test Results

- **Deliverable #:** `4` (*Final Deliverables at Day 50*)
- **Owner:** **Backend + QA** (`SHAIK PARVEENA` & `Ekansh Agnihotri`, Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Auth Implementation:** `api/auth.py`, `alembic/versions/0005_users_and_auth_sessions.py`, `argon2-cffi`
- **Status:** **PASS — Completed**

---

## 1. Role-Based Access Control (RBAC) Matrix

SalesGenie AI enforces **Argon2id** password hashing, **12-hour revocable bearer tokens** (`auth_sessions`), and **admin approval gating** (`pending` / `approved` / `rejected`) on all protected routes.

| Endpoint / Capability | Unauthenticated | Pending / Rejected User | Approved `member` | Approved `admin` |
| :--- | :---: | :---: | :---: | :---: |
| `POST /api/v1/auth/signup` *(Request access)* | Allowed (`role="member"`, `status="pending"`) | Allowed | Allowed | Allowed |
| `POST /api/v1/auth/login` | `200` only if `approved` | `403` (waiting / not approved) | `200` (12h bearer token) | `200` (12h bearer token) |
| `POST /api/v1/auth/logout` | `401` | `401` | `200` (revokes session) | `200` (revokes session) |
| `GET / POST / PATCH / DELETE /api/v1/leads*` | `401 AUTHENTICATION_REQUIRED` | `401` / `403` | **Allowed** | **Allowed** |
| `POST /api/v1/leads/import` *(Atomic CSV)* | `401` | `401` / `403` | **Allowed** | **Allowed** |
| AI Intelligence, Scoring, Outreach, Conversations, CRM Sync | `401` | `401` / `403` | **Allowed** | **Allowed** |
| Dashboard Analytics & Snapshots (`/api/v1/analytics*`) | `401` | `401` / `403` | **Allowed** | **Allowed** |
| `GET /api/v1/admin/user-requests` | `401` | `401` / `403` | `403 ADMIN_REQUIRED` | **Allowed** |
| `POST /api/v1/admin/user-requests/{id}/approve` | `401` | `401` / `403` | `403 ADMIN_REQUIRED` | **Allowed** |
| `POST /api/v1/admin/user-requests/{id}/reject` | `401` | `401` / `403` | `403 ADMIN_REQUIRED` | **Allowed** |

---

## 2. Automated Security Test Results (`QA-03`)

Executed in `salesgenie-backend` via `tests/api/test_auth.py`, `tests/api/test_api_and_security.py`, and related regression suites:

- **Suite Result:** **46 passed in 3.36s** (`0` failed, `0` skipped)

| Security Control | Test Verification | Result |
| :--- | :--- | :---: |
| **Missing / Invalid Bearer Token** | Protected `/api/v1/leads` requests without valid bearer token return `401 AUTHENTICATION_REQUIRED`; revoked sessions are rejected after logout. | **PASS** |
| **Admin Role Enforcement** | Regular `member` receives `403 ADMIN_REQUIRED` on `/api/v1/admin/user-requests*`. | **PASS** |
| **IDOR on Admin Approval/Rejection** | Regular `member` supplying a valid numeric `user_id` of another pending user cannot approve or reject the account (`403`; target remains `pending`). | **PASS** |
| **SQL Injection Resistance** | Parameterized SQLAlchemy ORM queries safely reject `DROP TABLE`, boolean tautology, and `UNION SELECT` strings in lead search without error or data leak. | **PASS** |
| **Signup Privilege Escalation** | `POST /api/v1/auth/signup` ignores or rejects attempts to self-assign `role="admin"`; accounts always initialize as `member` + `pending`. | **PASS** |
| **Transcript Privacy Boundary** | Raw call/meeting transcripts are processed in memory and **never persisted** to PostgreSQL; only structured summaries and action items are stored. | **PASS** |

---

## 3. Documented Authorization Boundary
- Leads operate as a **shared team workspace** (approved members share access to lead records). Cross-member lead ownership isolation is logged as a future multi-tenant enhancement, while the admin boundary is strictly enforced.

---

## 4. Evidence References
- `docs/QA-03_SECURITY_TEST_REPORT.md`
- `docs/authentication.md`
- `tests/api/test_auth.py`
- `tests/api/test_api_and_security.py`
