# Deliverable 03 — Latency Report (`p95` and AI Fallback Times)

- **Deliverable #:** `3` (*Final Deliverables at Day 50*)
- **Owner:** **Backend + AI/ML** (`SHAIK PARVEENA` & `RAGHAVI NANDANA Y`, Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Test Tools:** Locust `2.48.0` (isolated `salesgenie-loadtest` stack) & AI Provider Cascade Benchmark
- **Status:** **PASS — Completed**

---

## 1. Executive Summary

API and AI latency were benchmarked across three concurrency tiers (**10**, **25**, and **50** concurrent virtual users via Locust) and across the **multi-provider AI cascade** (`Gemini 3.5 Flash Lite` primary → `Ollama llama3.2:latest` local fallback).

- **API Load Test (`15,042` total requests):** **0.00% failure rate** across all 3 tiers; aggregate **`p95 = 54 ms`** at 50 concurrent users.
- **AI Primary vs. Fallback:** Switching primary inference from CPU-bound Ollama (`38s–86s`) to hosted `gemini-3.5-flash-lite` reduced interactive AI latency to **`~1–3s`**, while preserving automatic local Ollama fallback for offline resilience.

---

## 2. Locust API Load Test Results (`QA-02`)

### 2.1 Aggregate Latency by Concurrency Tier
| Concurrent Users | Duration | Total Requests | Failures | Throughput | Avg | p50 | **p95** | p99 | Max |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **10** | 6 min | 1,788 | 0 (0.00%) | 4.97 req/s | 19 ms | 17 ms | **36 ms** | 74 ms | 192 ms |
| **25** | 6 min | 4,471 | 0 (0.00%) | 12.42 req/s | 22 ms | 19 ms | **42 ms** | 100 ms | 203 ms |
| **50** | 6 min | 8,783 | 0 (0.00%) | 24.37 req/s | 26 ms | 20 ms | **54 ms** | 160 ms | 601 ms |

### 2.2 Per-Endpoint `p95` Latency Breakdown
| Endpoint | 10 Users (`p95`) | 25 Users (`p95`) | 50 Users (`p95`) |
| :--- |---:|---:|---:|
| `GET /api/v1/leads` | 30 ms | 36 ms | **46 ms** |
| `GET /api/v1/leads/{lead_id}` | 21 ms | 27 ms | **36 ms** |
| `GET /api/v1/analytics/summary` | 50 ms | 53 ms | **66 ms** |
| `GET /api/v1/analytics/recommendations` | 45 ms | 53 ms | **63 ms** |
| `POST /api/v1/auth/login` *(Argon2id hashing)* | 190 ms | 200 ms | **190 ms** |

---

## 3. AI Provider Cascade & Fallback Latency

`AI_PROVIDER_ORDER=google,xai,ollama`

| Provider Tier | Model | Typical Latency | Role & Behavior |
| :--- | :--- | :--- | :--- |
| **Primary (`google`)** | `gemini-3.5-flash-lite` | **`~1–3 s`** | Interactive Company Intelligence, Outreach Drafts, and Call Summarization (`HTTP 200` verified). |
| **Secondary (`xai`)** | `grok-4.7` *(optional)* | Skipped when `XAI_API_KEY` unset | Activates only if configured and Google fails/rate-limits. |
| **Fallback (`ollama`)** | `llama3.2:latest` (`http://host.docker.internal:11434`) | **`38 s – 86 s`** *(local CPU)* | Automatic deterministic fallback when cloud providers are unavailable or rate-limited. |

### Key Takeaways
1. All steady-state API read endpoints stay at or below **`66 ms` (`p95`)** even at 50 concurrent users.
2. `POST /api/v1/auth/login` maintains a consistent **`190–200 ms` (`p95`)** due to intentional **Argon2id** password-hashing resistance against brute-force attacks.
3. Moving primary AI inference to `gemini-3.5-flash-lite` eliminated the `38s–86s` CPU Ollama wait during live interactive sessions while retaining full offline fallback capability.

---

## 4. Evidence References
- `docs/QA-02_LOAD_TEST_REPORT.md`
- `TASKS/DEVOPS/DEV-02_Staging_Benchmark_Report.md`
- `TASKS/DEVOPS/DEV-04_Ollama_Production_Fallback_Report.md`
- `docs/GOOGLE_MODEL_CASCADE_INTEGRATION_REPORT.md`
