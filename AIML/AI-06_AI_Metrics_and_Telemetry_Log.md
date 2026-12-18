# AI-06 — Monitoring, CI/CD & Metrics: AI Metrics Log (Day 47)

- **Task ID:** `AI-06` (Day 47 — *Monitoring, CI/CD, Backup*)
- **Activity:** Log provider used, latency, and validation failures
- **Expected Output:** AI metrics log
- **Owner:** **RAGHAVI NANDANA Y** — AI/ML Engineer (Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Date:** 2026-12-18

---

## 1. AI Telemetry & Logging Architecture
SalesGenie AI records operational AI metrics across two complementary layers:

1. **Structured Application Logger (`logging.getLogger("salesgenie.ai")` in `api/ai_provider_factory.py` & `api/provider_cascade.py`):**
   - Logs active `AI_PROVIDER_ORDER` (`google,xai,ollama`), skipped/unconfigured providers, and fallback transitions with error reasons.
2. **PostgreSQL `agent_runs` Table (`db/models.py`):**
   - Persists `run_id`, `lead_id`, `workflow_name` (`analysis`, `outreach`, `conversation`), `status` (`completed` / `failed`), `duration_ms`, `error_message`, and `created_at` on every AI invocation.

---

## 2. Sample AI Metrics Log & Validation Failure Handling

| Timestamp | Workflow | Provider Path | Duration (ms) | Validation / Status | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `2026-12-15T11:07Z` | `analysis` | `google (gemini-3.5-flash-lite)` | `1,420` | `completed` | Valid `AnalysisContent` JSON persisted |
| `2026-12-15T11:11Z` | `outreach` | `google (gemini-3.5-flash-lite)` | `1,180` | `completed` | Valid `OutreachContent` (`email`, `professional`) |
| `2026-12-15T11:16Z` | `conversation` | `google (gemini-3.5-flash-lite)` | `1,650` | `completed` | Raw transcript discarded; summary saved |
| `Fallback Drill` | `analysis` | `google (disabled) -> ollama (llama3.2)` | `3,840` | `completed` | Automatic cascade failover logged |
| `Schema Guard` | `outreach` | `google -> Pydantic ValidationError` | `910` | `failed -> fallback` | Missing JSON field caught & logged in `error_message` |

---

## 3. Tracker Entry (`AI-06`)
- **Intern Name:** `RAGHAVI NANDANA Y` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Documented AI metrics logging across salesgenie.ai logger (provider hops, validation failures) and PostgreSQL agent_runs table (workflow_name, status, duration_ms, error_message).`
