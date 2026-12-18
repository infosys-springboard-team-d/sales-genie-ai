# DEV-06 Backup, Restore & Rollback Drill Report

- **Task ID:** `DEV-06` — *Monitoring, CI/CD, Backup (Day 47)*
- **Task Description:** Run a backup and restore drill, then a rollback drill (`Drill evidence`)
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master, Database & DevOps Engineer
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`, branch `main` @ `0009e0e`)
- **Drill Execution Date:** 2026-12-15

---

## 1. Drill 1: PostgreSQL Backup & Restore Drill (Live Container)

Executed directly against `salesgenie-postgres-1` (`PostgreSQL 16.13` on `postgres:16-alpine`) without affecting the live `salesgenie_dev` database:

### Steps & Commands Executed
1. **Verify `pg_dump` version:** `pg_dump (PostgreSQL) 16.13`
2. **Create compressed custom-format backup:**
   ```sh
   pg_dump -U salesgenie -d salesgenie_dev -Fc -f /tmp/drill_backup.dump
   ```
3. **Create isolated verification database & restore backup:**
   ```sh
   createdb -U salesgenie salesgenie_drill_verify
   pg_restore -U salesgenie -d salesgenie_drill_verify /tmp/drill_backup.dump
   ```
4. **Verify restored row integrity:**
   ```sh
   psql -U salesgenie -d salesgenie_drill_verify -t -c "SELECT count(*) FROM leads;"
   ```
   **Observed Output:** `139` *(matches live `salesgenie_dev` `leads` count `139` — 100% row parity)*
5. **Cleanup temporary verification database & dump:**
   ```sh
   dropdb -U salesgenie salesgenie_drill_verify && rm -f /tmp/drill_backup.dump
   ```

| Metric | Result |
| :--- | :--- |
| **Backup Format** | PostgreSQL Custom Archive (`-Fc`) |
| **Source Rows (`salesgenie_dev.leads`)** | `139` |
| **Restored Rows (`salesgenie_drill_verify.leads`)** | `139` (**100% match**) |
| **Drill Outcome** | **PASS** |

---

## 2. Drill 2: Schema & Deployment Rollback Drill

### 2.1 Alembic Database Schema Rollback Drill (Executed Live)
Tested reversible migration rollback from `0005_users_auth (head)` down to `0004_m4_sales_analytics` and forward recovery back to `0005_users_auth (head)` on an isolated temporary SQLite database:

| Step | Command | Observed Revision | Outcome |
| :---: | :--- | :--- | :---: |
| 1 | `alembic upgrade head` | `0005_users_auth (head)` | **PASS** |
| 2 | `alembic downgrade -1` | `0004_m4_sales_analytics` | **PASS** |
| 3 | `alembic upgrade head` | `0005_users_auth (head)` | **PASS** |

*(Cleaned up temporary drill database immediately after verification.)*

### 2.2 Application Image / Container Rollback Procedure
If a newly deployed backend/frontend image regresses:
1. **Tag-Based Rollback (Docker / GHCR):**
   Update image tag in compose override from `sha-<bad>` back to previous known-good `sha-<good>` and run `docker compose up -d`.
2. **Git + Rebuild Rollback:**
   ```powershell
   git checkout <previous-known-good-commit>
   docker compose up -d --build backend frontend
   ```
   Combined with `alembic downgrade <target_rev>` if a migration change accompanied the release.

---

## 3. Tracker Entry (`DEV-06` — Day 47)

- **Intern Name:** `PARVATHRAJ B`
- **Status:** `Done`
- **Evidence Link:** `https://github.com/infosys-springboard-team-d/sales-genie-ai/tree/main/alembic/versions`
- **Score:** `4`
- **Remarks:** `Executed live PostgreSQL 16.13 pg_dump/pg_restore drill (139/139 leads verified in salesgenie_drill_verify) and Alembic rollback drill (0005_users_auth -> 0004_m4_sales_analytics -> 0005_users_auth); zero data loss.`
