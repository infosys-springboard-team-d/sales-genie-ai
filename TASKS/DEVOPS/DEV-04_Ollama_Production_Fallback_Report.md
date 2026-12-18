# DEV-04 Integration & Failure Handling — Ollama Production Fallback Decision

- **Task ID:** `DEV-04` — *Integration and Failure Handling (Day 44)*
- **Task Description:** Decide and document where the Ollama fallback runs in production (`container` or `host`) (`Updated compose file`)
- **Owner:** **PARVATHRAJ B** — Project Lead / Scrum Master, Database & DevOps Engineer
- **Project:** **SalesGenie AI** (`infosys-springboard-team-d/sales-genie-ai`, branch `main` @ `0009e0e`)
- **Date:** 2026-12-15

---

## 1. Current Failover Architecture

SalesGenie AI configures a deterministic multi-provider AI cascade via `AI_PROVIDER_ORDER=google,xai,ollama`:
1. **Primary (`google`):** `gemini-3.5-flash-lite` via Google Generative Language OpenAI-compatible endpoint (`200 OK` verified in staging).
2. **Secondary (`xai`):** Optional `grok-4.7` when `XAI_API_KEY` is configured.
3. **Fallback (`ollama`):** `llama3.2:latest` via `OLLAMA_BASE_URL` (`http://host.docker.internal:11434` in `compose.yaml` local dev).

---

## 2. Production Placement Decision: Host vs. Containerized Ollama

| Criteria | Option A: Host-Installed Ollama (`host.docker.internal:11434`) | Option B: Containerized Ollama (`ollama/ollama` service in Compose) |
| :--- | :--- | :--- |
| **GPU / Hardware Access** | Direct host GPU / Metal / CUDA access with zero Docker GPU runtime setup | Requires NVIDIA Container Toolkit on GPU hosts; CPU-only on standard VMs |
| **Portability & Reproducibility** | Depends on host OS daemon pre-installed and running | **100% self-contained** in Docker Compose with pinned image & volume |
| **Network Isolation** | Requires `extra_hosts: host.docker.internal:host-gateway` | Stays strictly inside internal Docker bridge network (`http://ollama:11434`) |
| **Model Persistence** | Stored in host user profile (`~/.ollama`) | Stored in named Docker volume (`salesgenie-ollama-data:/root/.ollama`) |

### Decision
- **Local Dev / Single-Workstation Demo:** Keep **Host Ollama** (`http://host.docker.internal:11434`) as configured in `compose.yaml` (verified `200 OK` from inside `salesgenie-backend-1`).
- **Cloud / Production Deployment:** Use **Containerized Ollama (`ollama/ollama`)** on an internal-only Docker network (`http://ollama:11434`) with an optional Compose profile (`profiles: ["ollama-local"]`) so deployments are reproducible without host daemon drift.

---

## 3. Production Compose Override (`compose.prod.yaml` Reference)

```yaml
services:
  ollama:
    image: ollama/ollama:latest
    profiles: ["ollama-local"]
    restart: unless-stopped
    volumes:
      - salesgenie-ollama-data:/root/.ollama
    healthcheck:
      test: ["CMD", "ollama", "list"]
      interval: 15s
      timeout: 5s
      retries: 5

  backend:
    environment:
      OLLAMA_BASE_URL: http://ollama:11434
      OLLAMA_MODEL: llama3.2:latest

volumes:
  salesgenie-ollama-data:
```

---

## 4. Tracker Entry (`DEV-04` — Day 44)

- **Intern Name:** `PARVATHRAJ B`
- **Status:** `Done`
- **Evidence Link:** `https://github.com/infosys-springboard-team-d/sales-genie-ai/blob/main/compose.yaml`
- **Score:** `4`
- **Remarks:** `Documented Ollama fallback placement decision: host.docker.internal:11434 for local GPU/dev (verified 200 OK) and containerized ollama/ollama internal service (http://ollama:11434) with persistent volume for reproducible production.`
