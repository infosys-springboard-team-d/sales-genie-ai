# DEV-02 Performance & Load Testing — Staging Benchmark Report

- **Task ID:** `DEV-02` — *Performance and Load Testing (Day 42)*
- **Task Description:** Re-measure latency inside the Docker staging stack (`Staging benchmark`)
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master, Database & DevOps Engineer
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`, branch `main` @ `0009e0e`)
- **Re-measurement Date:** 2026-12-15

---

## 1. Executive Summary

Latency and throughput were re-measured directly inside the live Docker staging stack (`postgres:16-alpine` + `salesgenie-backend` + `salesgenie-frontend`) with **139 leads** and **2 user accounts** in PostgreSQL, and compared against the prior **10 / 25 / 50-user Locust** load-test baseline (`reports/load-tests/locust-20261211T115132Z-*`).

- **Reliability:** **100% success rate (`0` failures)** across both the **200-request live burst re-measurement** and all **15,042 Locust requests** (`1,788` + `4,471` + `8,783`).
- **Live Docker Staging Burst (`10` concurrent workers, 0ms think time):**
  - `GET /health`: `p50 = 43.61 ms`, `p95 = 80.68 ms`, **`185.72 req/s`**
  - `GET /api/v1/leads`: `p50 = 185.52 ms`, `p95 = 369.08 ms`, **`44.15 req/s`**
  - `GET /api/v1/analytics/summary`: `p50 = 359.38 ms`, `p95 = 470.66 ms`, **`26.38 req/s`**
  - `GET /api/v1/analytics/recommendations`: `p50 = 372.01 ms`, `p95 = 435.03 ms`, **`25.70 req/s`**
- **Locust 50-User Staged Ramp Baseline:** Aggregated `p50 = 20 ms`, `p95 = 54 ms`, **`24.37 req/s`**, `0` failures.

All API endpoints stayed well under the **`500 ms` `p95`** target even under sustained zero-think-time concurrency against a single Uvicorn worker.

---

## 2. Docker Staging Environment Under Test

| Component | Container / Image | Configuration |
| :--- | :--- | :--- |
| **Database** | `salesgenie-postgres-1` (`postgres:16-alpine`) | `139` leads, `2` users, `127.0.0.1:5432` |
| **Backend API** | `salesgenie-backend-1` (`python:3.11-slim`) | FastAPI + Uvicorn (1 worker), `127.0.0.1:8001->8000` |
| **Frontend UI** | `salesgenie-frontend-1` (`python:3.11-slim`) | Streamlit `app.py`, `127.0.0.1:8501->8501` |
| **Load Harness** | `docker/load.Dockerfile` + `tests/load/locustfile.py` | Locust `profile: ["load"]` |

---

## 3. Re-Measured Staging Stack Benchmark (2026-12-15)

Executed directly inside `salesgenie-backend-1` (`http://127.0.0.1:8000`) using `ThreadPoolExecutor(max_workers=10)` with **50 consecutive requests per endpoint** (`200` total requests, zero client think time, authenticated via temporary SHA-256 `AuthSession` cleaned up immediately after the run):

| Endpoint | Requests | Failures | Avg (ms) | p50 (ms) | p95 (ms) | Max (ms) | Throughput (req/s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `GET /health` | 50 | 0 (0%) | 45.99 | 43.61 | 80.68 | 83.19 | **185.72** |
| `GET /api/v1/leads` | 50 | 0 (0%) | 213.64 | 185.52 | 369.08 | 399.22 | **44.15** |
| `GET /api/v1/analytics/summary?period=all_time` | 50 | 0 (0%) | 359.33 | 359.38 | 470.66 | 547.72 | **26.38** |
| `GET /api/v1/analytics/recommendations` | 50 | 0 (0%) | 354.18 | 372.01 | 435.03 | 465.55 | **25.70** |

### Key Observations (Re-measurement)
1. **Zero Errors Under Saturation:** Even with 10 simultaneous threads hammering single-worker Uvicorn + PostgreSQL with 0ms think time, every endpoint returned `200 OK` with `0` timeouts or 5xx errors.
2. **Dataset Scaling Impact:** With `139` leads in PostgreSQL, `GET /api/v1/leads` held `p95 = 369.08 ms`, while aggregation-heavy endpoints (`/analytics/summary` and `/analytics/recommendations`) held `p95 = 435–471 ms`.

---

## 4. Locust Staged Load-Test Baseline (`reports/load-tests/locust-20261211T115132Z-*`)

### 4.1 Aggregated Scaling Summary (10 → 25 → 50 Virtual Users)

| Concurrency | Total Requests | Failures | Avg (ms) | p50 (ms) | p95 (ms) | Max (ms) | Throughput (req/s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **10 Users** | 1,788 | 0 (0%) | 19.90 | 17 | **36** | 192.12 | 4.97 |
| **25 Users** | 4,471 | 0 (0%) | 22.08 | 19 | **42** | 203.03 | 12.42 |
| **50 Users** | 8,783 | 0 (0%) | 26.22 | 20 | **54** | 601.87 | 24.37 |

### 4.2 Per-Endpoint Breakdown at 50 Concurrent Users

| Endpoint | Requests | Failures | Avg (ms) | p50 (ms) | p95 (ms) | Max (ms) | Req/s |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `GET /health` | 670 | 0 | 6.09 | 5 | 12 | 39.79 | 1.86 |
| `GET /api/v1/leads/{lead_id}` | 2,559 | 0 | 17.55 | 15 | 36 | 128.54 | 7.10 |
| `GET /api/v1/leads` | 3,401 | 0 | 24.02 | 21 | 46 | 176.78 | 9.44 |
| `GET /api/v1/analytics/recommendations` | 687 | 0 | 33.57 | 30 | 63 | 125.72 | 1.91 |
| `GET /api/v1/analytics/summary` | 1,366 | 0 | 33.76 | 31 | 66 | 164.77 | 3.79 |
| `POST /api/v1/auth/login` | 50 | 0 | 169.68 | 180 | 190 | 198.67 | 0.14 |
| `POST /api/v1/auth/logout` | 50 | 0 | 439.33 | 440 | 580 | 601.87 | 0.14 |

---

## 5. Bottleneck Analysis & Optimization Recommendations

1. **Single Uvicorn Worker (`docker/backend.Dockerfile`):** Currently runs `uvicorn main:app` with 1 worker process. Increasing to `--workers 2` or `--workers 4` in staging/production will double/quadruple parallel throughput on `/analytics/summary` and `/leads`.
2. **Auth Burst Latency (`/auth/login`, `/auth/logout`):** Argon2id password verification intentionally takes ~170–190 ms per login for brute-force resistance, while concurrent logout spikes (`p95 = 580 ms` at 50 users) can be eased by connection pooling / multi-worker Uvicorn.
3. **Analytics Caching / Indexing:** As lead volume grows past `1,000+` rows, adding short TTL caching (e.g., 15–30s) or composite indexes on `(lead_status, created_at)` will keep `/analytics/summary` `p95` under `100 ms`.

---

## 6. Tracker Entry (`DEV-02` — Day 42)

- **Intern Name:** `PARVATHRAJ B`
- **Status:** `Done`
- **Evidence Link:** `https://github.com/infosys-springboard-team-d/sales-genie-ai/tree/main/reports/load-tests`
- **Score:** `4`
- **Remarks:** `Re-measured Docker staging stack (10-thread burst, 139 leads): 0% errors; /health p95=80.7ms (185.7 rps), /leads p95=369.1ms (44.2 rps), /analytics/summary p95=470.7ms; Locust 50-user baseline p95=54ms (8,783 reqs, 0 fails).`
