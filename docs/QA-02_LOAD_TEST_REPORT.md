# QA-02 — Locust Load Test Report

**Execution date:** 11 December 2026

**Status:** Complete — all three requested concurrency tiers ran successfully.

## Executive summary

The Locust harness was run against an isolated Docker Compose PostgreSQL/backend stack using synthetic data and authenticated API workflows. All three requested tiers completed with **0 request failures**.

| Concurrent users | Duration | Requests | Request failures | Throughput | Aggregate avg | p50 | p95 | p99 | Max |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 6 min | 1,788 | 0 (0.00%) | 4.97 req/s | 19 ms | 17 ms | 36 ms | 74 ms | 192 ms |
| 25 | 6 min | 4,471 | 0 (0.00%) | 12.42 req/s | 22 ms | 19 ms | 42 ms | 100 ms | 203 ms |
| 50 | 6 min | 8,783 | 0 (0.00%) | 24.37 req/s | 26 ms | 20 ms | 54 ms | 160 ms | 601 ms |

Percentiles and aggregate latency include the small number of login/logout requests as well as workload requests. See the per-endpoint results in the CSV/HTML outputs for detail.

### Per-endpoint p95 response times

| Endpoint | 10 users | 25 users | 50 users |
|---|---:|---:|---:|
| `GET /api/v1/leads` | 30 ms | 36 ms | 46 ms |
| `GET /api/v1/leads/{lead_id}` | 21 ms | 27 ms | 36 ms |
| `GET /api/v1/analytics/summary` | 50 ms | 53 ms | 66 ms |
| `GET /api/v1/analytics/recommendations` | 45 ms | 53 ms | 63 ms |
| `POST /api/v1/auth/login` | 190 ms | 200 ms | 190 ms |

## Test setup

- **Load generator:** Locust 2.48.0, in its own Compose `load` profile container.
- **Target:** FastAPI backend at `http://backend:8000` on the private Compose network.
- **Backend/database:** Python 3.11 backend and PostgreSQL 16 Alpine.
- **Isolation:** Dedicated Compose project `salesgenie-loadtest`, separate PostgreSQL volume and `salesgenie_loadtest` database. The regular application database and frontend were not used.
- **Data:** 100 synthetic leads plus a temporary approved synthetic member account, provisioned only after a guard verifies the load-test database name. The password is generated at run time, passed to the Locust container, and is not written to source or printed.
- **Pacing:** 2 new users/second; each virtual user waits a random 1–3 seconds between tasks.
- **Workload:** Auth login/logout, lead list, lead detail, analytics summary, follow-up recommendations, and health check. AI generation, CRM calls, bulk import, and database-changing application workflows are excluded.
- **Request behavior:** All requests use the API response status; lead-list responses are also checked for seeded data. Login or seed-data failures are reported as Locust failures rather than silently ignored.
- **Container runtime:** The `docker compose` CLI in this environment uses Podman Compose.

## Interpretation and limitations

1. All three tiers completed with zero HTTP/Locust failures. Aggregate p95 was 36 ms at 10 users, 42 ms at 25 users, and 54 ms at 50 users.
2. The 50-user run's aggregate maximum was 601 ms. Its logout p95 was 580 ms because all 50 virtual users log out together during shutdown. This stop-time burst is not representative of steady-state workload; normal read-endpoint p95 remained at or below 66 ms.
3. No formal production SLO or acceptance threshold was supplied. These results demonstrate the tested local stack's behavior; they do not establish production capacity or a service-level guarantee.
4. Host/backend/PostgreSQL CPU and memory were not sampled during the runs. Add resource monitoring before using this as capacity planning evidence.
5. These are read-focused API tests, not browser/UI load tests. AI model capacity is intentionally outside this run.

## Re-running the test

Run all three tiers:

```sh
bash scripts/run_load_test.sh all
```

The repository's `.env` must contain the `POSTGRES_PASSWORD` required by Compose. The script uses isolated host ports `25432` (PostgreSQL) and `28001` (backend) by default; set `POSTGRES_HOST_PORT` and/or `BACKEND_HOST_PORT` before invoking it if those ports are already in use.

Run a single tier:

```sh
bash scripts/run_load_test.sh 10
bash scripts/run_load_test.sh 25
bash scripts/run_load_test.sh 50
```

The default duration is six minutes per tier, with two users spawned per second. Adjust duration/spawn rate when needed:

```sh
LOADTEST_RUN_TIME=3m LOADTEST_SPAWN_RATE=5 bash scripts/run_load_test.sh 25
```

The script builds the load runner, starts the isolated database/backend, provisions synthetic test data, executes Locust entirely in containers, and writes timestamped CSV and HTML reports under `reports/load-tests/`. It retains the isolated database volume for repeat runs. Stop the test containers without deleting the data using:

```sh
docker compose -p salesgenie-loadtest down
```

Use `docker compose -p salesgenie-loadtest down -v` only when intentionally deleting the isolated load-test database.

## Raw results

Results for the full-duration batch use the `20261211T115132Z` timestamp:

- [10-user Locust HTML report](../reports/load-tests/locust-20261211T115132Z-10-users.html)
- [10-user stats CSV](../reports/load-tests/locust-20261211T115132Z-10-users_stats.csv)
- [25-user Locust HTML report](../reports/load-tests/locust-20261211T115132Z-25-users.html)
- [25-user stats CSV](../reports/load-tests/locust-20261211T115132Z-25-users_stats.csv)
- [50-user Locust HTML report](../reports/load-tests/locust-20261211T115132Z-50-users.html)
- [50-user stats CSV](../reports/load-tests/locust-20261211T115132Z-50-users_stats.csv)
