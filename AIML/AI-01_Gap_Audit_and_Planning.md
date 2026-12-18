# AI-01 — Gap Audit & Planning (Day 41)

- **Task ID:** `AI-01` (Day 41 — *Gap Audit and Planning*)
- **Activity:** Review the cascade, schemas, and known AI defects
- **Expected Output:** Gap list
- **Owner:** **RAGHAVI NANDANA Y** — AI/ML Engineer (Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Date:** 2026-12-18

---

## 1. Audited Codebase Files
- **Provider Cascade & Config:** `api/ai_provider_factory.py`, `api/provider_cascade.py`, `api/model_provider.py`
- **AI Workflows & Schemas:** `api/analysis.py`, `api/outreach.py`, `api/conversations.py`, `api/schemas.py`
- **Scoring & Recommendations:** `api/scoring.py`

---

## 2. Identified AI/ML Gap List

| Gap ID | Component | Observed State | Risk / Impact | Planned Remediation |
| :---: | :--- | :--- | :---: | :--- |
| **AI-GAP-01** | `api/model_provider.py` (`L20`) | `ChatProviderConfig.timeout_seconds` defaults to **`180.0s`** | If an upstream provider hangs, failover exceeds interactive UI patience | Tighten per-provider timeout budget (`<= 4.5s` per provider, worst case `< 5s`) |
| **AI-GAP-02** | `api/ai_provider_factory.py` (`L68`) | Default `GOOGLE_AI_MODEL` fallback is `"gemini-4-hydrogen"`, while `.env` uses `gemini-3.5-flash-lite` (and `gemini-2.5-flash` returns `404`) | Mismatched model name causes `404` before falling back to Ollama | Standardize `GOOGLE_AI_MODEL=gemini-3.5-flash-lite` across `.env` & deployment docs |
| **AI-GAP-03** | Prompt-injection surface | Lead notes, CSV fields, and uploaded PDF/text attachments feed into prompts | Untrusted input could try to alter JSON schema or tone | Run 12 prompt-injection test cases (`AI-03`) & enforce strict Pydantic JSON parsing |
| **AI-GAP-04** | Local CPU Ollama latency | `llama3.2:latest` on host CPU can take several seconds on long transcripts | Slower fallback when cloud Gemini is disabled | Bound prompt context length and verify fallback behavior (`AI-04`) |
| **AI-GAP-05** | Telemetry granularity | `AgentRun` records `workflow_name`, `status`, and `duration_ms`, while provider hops rely on app logs | Harder to audit which provider served each run | Track `provider_name`, `duration_ms`, and Pydantic validation failures (`AI-06`) |

---

## 3. Tracker Entry (`AI-01`)
- **Intern Name:** `RAGHAVI NANDANA Y` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Audited provider cascade (ai_provider_factory.py), Pydantic schemas, and scoring; documented 5 AI gaps including 180s default timeout, Gemini model alignment, and prompt-injection surface.`
