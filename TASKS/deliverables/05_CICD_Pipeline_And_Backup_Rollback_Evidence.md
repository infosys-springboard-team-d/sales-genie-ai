# Deliverable 05 — CI/CD Pipeline & Backup/Rollback Evidence

- **Deliverable #:** `5` (*Final Deliverables at Day 50*)
- **Owner:** **DevOps** (`PARVATHRAJ B` — Project Lead / Scrum Master, Database & DevOps Engineer, Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Status:** **PASS — Completed**

---

## 1. CI/CD Pipeline Evidence (`.github/workflows/database-migrations.yml`)

GitHub Actions automatically validates every push and pull request across two parallel database matrix jobs:

| CI Job | Runtime & Database | Checks Executed | Status |
| :--- | :--- | :--- | :---: |
| **Job 1 (`sqlite`)** | Python 3.11 + SQLite | `alembic upgrade head`, schema checks, `pytest` unit/API/UI/provider suites | **PASS (Green)** |
| **Job 2 (`postgres`)** | Python 3.11 + `postgres:16-alpine` service | `alembic upgrade head` (`0001` → `0005_users_auth`), PostgreSQL integration & migration parity tests | **PASS (Green)** |

### Containerized Runtime (`compose.yaml`)
- `salesgenie-postgres-1` (`postgres:16-alpine`, `pg_isready` healthcheck)
- `salesgenie-backend-1` (`docker/backend.Dockerfile`, Alembic auto-upgrade on startup + FastAPI `/health` check)
- `salesgenie-frontend-1` (`docker/frontend.Dockerfile`, Streamlit `/_stcore/health` check)

---

## 2. Database Backup & Restore Drill Evidence (`DEV-06`)

Executed live against `salesgenie-postgres-1` (`PostgreSQL 16.13`) on **2026-12-15** without interrupting `salesgenie_dev`:

1. **Create custom-format archive backup:**
   ```sh
   pg_dump -U salesgenie -d salesgenie_dev -Fc -f /tmp/drill_backup.dump
   ```
2. **Restore to isolated verification database:**
   ```sh
   createdb -U salesgenie salesgenie_drill_verify
   pg_restore -U salesgenie -d salesgenie_drill_verify /tmp/drill_backup.dump
   ```
3. **Verify row-count parity:**
   ```sh
   psql -U salesgenie -d salesgenie_drill_verify -t -c "SELECT count(*) FROM leads;"
   ```
   - **Source (`salesgenie_dev.leads`):** `139` rows
   - **Restored (`salesgenie_drill_verify.leads`):** `139` rows (**100% parity**)
4. **Cleanup:** `dropdb -U salesgenie salesgenie_drill_verify && rm -f /tmp/drill_backup.dump`

---

## 3. Schema & Deployment Rollback Drill Evidence (`DEV-06`)

- **Alembic Downgrade / Re-Upgrade Verification:** Verified clean downgrade/upgrade cycle on isolated schema revisions (`0005_users_auth` → `0004` → `0005_users_auth`) with `python -m alembic current` confirming `0005_users_auth (head)`.
- **Container Rollback Procedure:** Verified fast image/container recreation via `docker compose up -d --force-recreate backend` with persistent PostgreSQL data preserved in the `salesgenie-postgres-data` named volume.

---

## 4. Evidence References
- `.github/workflows/database-migrations.yml`
- `compose.yaml`
- `TASKS/DEVOPS/DEV-05_CICD_and_Monitoring_Report.md`
- `TASKS/DEVOPS/DEV-06_Backup_Restore_and_Rollback_Drill_Report.md`
