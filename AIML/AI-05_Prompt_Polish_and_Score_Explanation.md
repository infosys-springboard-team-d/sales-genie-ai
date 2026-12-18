# AI-05 — Backlog Features & Polish: Updated Prompts & Score Explanation (Day 46)

- **Task ID:** `AI-05` (Day 46 — *Backlog Features and Polish*)
- **Activity:** Improve outreach prompts for tone and consistency; add a score-explanation text per lead
- **Expected Output:** Updated prompts
- **Owner:** **RAGHAVI NANDANA Y** — AI/ML Engineer (Team-D)
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`)
- **Date:** 2026-12-18

---

## 1. Outreach & Analysis Prompt Refinements
- **Outreach Composer (`api/outreach.py`):**
  - Parameterized by `draft_type` (`email` / `message`), `tone` (`professional`, `friendly`, `direct`, `consultative`), and `length` (`short`, `medium`, `long`).
  - Grounded strictly in saved `CompanyInsight` and recent `Activities` so drafts cite real prospect pain points instead of generic filler.
  - Enforces human-in-the-loop editing (`Save edits`, download, `mailto`/Gmail export) with zero auto-sending.
- **Company Analysis (`api/analysis.py`):**
  - Enforces concise executive `summary`, structured `pain_points`, and an actionable `pitch_angle` tailored to the lead's `industry`.
- **Conversations (`api/conversations.py`):**
  - Extracts `summary`, `key_points`, `action_items`, and `sentiment` while discarding raw transcripts immediately after processing.

---

## 2. Per-Lead Score Explanation (`api/scoring.py`)
Every lead receives a `0–100` Sales-Readiness score across 4 transparent pillars (`Fit`, `Engagement`, `Intent`, `Decision Readiness` — `0–25` each) accompanied by:
1. **`rationale` string (`L64`, `L113`):** Explains why the lead received its score based on profile completeness, recent activity recency, and stage.
2. **`recommend_next_action` (`L131–L195`):** Returns stage-aware guidance and rationale (e.g., active `Proposal` procurement alignment, `0` touches in 30 days initial touchpoint, or high-readiness priority follow-up).

---

## 3. Tracker Entry (`AI-05`)
- **Intern Name:** `RAGHAVI NANDANA Y` | **Status:** `Done` | **Score:** `4`
- **Remarks:** `Polished outreach/analysis prompts for tone, length & grounding consistency and verified per-lead 0-100 score rationale and next-action explanations in api/scoring.py.`
