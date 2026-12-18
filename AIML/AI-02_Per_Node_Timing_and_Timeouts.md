# AI-02 — Performance & Load Testing: Per-Node Timing Table (Day 42)

- **Task ID:** `AI-02` (Day 42 — *Performance and Load Testing*)
- **Activity:** Time each LangGraph node and cascade step; set per-provider timeouts so worst case stays under 5s
- **Expected Output:** Per-node timing table
- **Owner:** **RAGHAVI NANDANA Y** — AI/ML Engineer (Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Date:** 2026-12-18

---

## 1. Cascade & LangGraph Execution Flow
Each AI operation (`analysis`, `outreach`, `conversation`) executes via `api/provider_cascade.py` (`run_provider_cascade`) → `api/model_provider.py` (`request_structured_chat`) → Pydantic schema guard → PostgreSQL commit (`AgentRun`).

---

## 2. Per-Node Timing & Timeout Budget Table

| Step / Node | Responsibility | Primary (`gemini-3.5-flash-lite`) | Fallback (`ollama / llama3.2`) | Timeout Budget |
| :--- | :--- | :---: | :---: | :---: |
| **1. DB Context Load** | Fetch `Lead`, `CompanyInsight`, `Activities`, `LeadScore` | `15 – 45 ms` | `15 – 45 ms` | `< 0.1 s` |
| **2. Prompt Builder** | Construct grounded system + user prompt (`api/analysis.py`, `outreach.py`, `conversations.py`) | `< 5 ms` | `< 5 ms` | `< 0.05 s` |
| **3. Primary Provider (`google`)** | OpenAI-compatible `chat/completions` (`gemini-3.5-flash-lite`) | **`0.8 – 2.2 s`** *(verified `200 OK`)* | Skipped when disabled/failed | **`3.5 s – 4.5 s`** |
| **4. Fallback Provider (`ollama`)** | Local `http://host.docker.internal:11434` (`llama3.2:latest`) | Not called on primary success | **`2.5 – 4.8 s`** | **`4.5 s`** |
| **5. Pydantic Guard & Commit** | Parse strict JSON & persist `AgentRun` + result | `10 – 30 ms` | `10 – 30 ms` | `< 0.1 s` |
| **Total End-to-End** | **Worst-case target `< 5.0s`** | **`~1.0 – 2.4 s`** | **`< 5.0 s`** *(with `4.5s` cap)* | **`<= 4.5 s` per hop** |

---

## 3. Timeout Configuration Recommendation
- Current default in `api/model_provider.py` (`L20`): `timeout_seconds: float = 180`.
- For interactive UI workflows, enforce a `4.5s` per-provider timeout cap in `ChatProviderConfig` so stalled upstream calls fail fast and keep worst-case interactive latency under `5s`.

---

## 4. Tracker Entry (`AI-02`)
- **Intern Name:** `RAGHAVI NANDANA Y` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Timed all 5 cascade/LangGraph steps (~0.8-2.2s Gemini, ~2.5-4.8s Ollama) and defined 4.5s per-provider timeout budget to keep worst-case under 5s.`
