# SalesGenie AI — Development and Repository Setup

**Status:** Milestone 1 is published; Milestone 2 outreach/scoring implementation is on its feature branch; scoring accuracy and team sign-off remain unverified

**Prepared:** 3 November 2026

**Selected baseline:** Python + FastAPI + Streamlit + SQLAlchemy + Alembic; SQLite for local development, PostgreSQL for production; local Ollama by default, with opt-in Google AI and xAI fallbacks

> The GitHub repository contains the Milestone 1 baseline on `main`. Milestone 2 changes are developed on a separate feature branch. The requester confirms that team members approved the SRS/API contract; individual approval references are not included here.

## 1. Prerequisites

- Python 3.10 or newer (training-guide minimum); Python 3.11 is used by CI. This workspace was verified with Python 3.13.5.
- Git.
- Docker Engine/Desktop with Compose for the full containerized stack or local PostgreSQL.
- Ollama for local company analysis; Google AI and xAI are optional hosted
  providers controlled by `AI_PROVIDER_ORDER`.

## 2. Repository and branch workflow

Clone the existing repository and create a feature branch from the current `main` baseline:

```powershell
git clone https://github.com/infosys-springboard-team-d/sales-genie-ai.git
Set-Location .\sales-genie-ai
git fetch origin
git branch --all
git switch -c feature/milestone-2 origin/main
```

Proposed branch policy:

- `main`: reviewed, demoable baseline; protect it from direct pushes.
- `develop`: shared integration branch, if the team agrees to use it.
- `feature/<ticket>-<short-name>`: short-lived task branches (Milestone 2 uses `feature/milestone-2`).
- Submit changes through pull requests; require at least one teammate review and passing tests before merging.
- Do not commit `.env`, local databases containing real data, virtual environments, caches, or credentials.

Before creating `develop`, check `git branch --all` and coordinate with repository owners to avoid creating a conflicting branch or overwriting existing work.

## 3. Windows virtual environment

From the current project root in PowerShell:

```powershell
python --version
git --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use the team's approved execution policy or invoke the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The repository provides a root `requirements.txt`, `.env.example`, and `.gitignore`. Version ranges are declared in the manifest; the team should lock and approve exact versions before deployment.

## 4. Environment configuration

Copy the example file locally and fill only local values:

```powershell
Copy-Item .env.example .env
```

The checked-in `.env.example` contains local-safe placeholders:

```dotenv
DATABASE_URL=sqlite:///./salesgenie.db
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2:latest
AI_PROVIDER_ORDER=google,xai,ollama
GOOGLE_API_KEY=
GOOGLE_AI_MODEL=gemini-4-hydrogen
XAI_API_KEY=
XAI_MODEL=grok-4.7
API_BASE_URL=http://127.0.0.1:8000
```

The provider order is a fallback chain. Providers with missing API keys are
skipped with a warning; Ollama remains the final local fallback. Set
`AI_PROVIDER_ORDER=ollama` for local-only use, or remove the setting to retain
the code's Ollama-only default. Hosted providers receive the lead details or
transcript used in the request, so add their keys only when that data may be
sent to those services. Keep real keys in the ignored `.env`, never in Git.

Install and start Ollama for Windows, then download the configured model:

```powershell
ollama pull llama3.2:latest
```

Ollama serves its local API at `http://127.0.0.1:11434` by default. Set
`OLLAMA_BASE_URL` and `OLLAMA_MODEL` if the server or model differs. Use a
PostgreSQL `DATABASE_URL` for production configuration and local parity tests
when required. Keep actual passwords and any credentials out of documentation,
terminal recordings, screenshots, and commits.

## 5. Local services

The existing guides/screenshots indicate a FastAPI backend on port `8000` and a Streamlit UI on port `8501`. Apply the migration and load repeatable synthetic data first:

```powershell
python -m alembic upgrade head
python -m db.seed
```

Start the API:

```powershell
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

In a second PowerShell window, activate the same virtual environment and run:

```powershell
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Expected local endpoints:

- API: `http://127.0.0.1:8000`
- API documentation: `http://127.0.0.1:8000/docs`
- Streamlit: `http://127.0.0.1:8501`

FastAPI serves interactive API docs at `http://127.0.0.1:8000/docs` and OpenAPI JSON at `http://127.0.0.1:8000/openapi.json`. The Streamlit Leads screen supports searching/filtering, lead detail edits and lifecycle status, company analysis, and viewing saved insights. Separate pages handle manual add and CSV import. CSV is all-or-nothing: any invalid or duplicate row rejects the file without creating any of its otherwise-valid rows.

The Outreach Strategy screen supports saved lead scores and recommendations,
activity logging, and Ollama-generated email/message drafts with tone, length,
goal, and pain-point inputs. Drafts can be regenerated, edited, copied or
downloaded, and opened in a local email client for user review; the app does
not send email. The scoring implementation is an explainable rule-based
estimate, not a calibrated conversion probability. The workbook's 85% scoring
accuracy target remains unverified until the team supplies a labeled test set
and rubric; see [MILESTONE_2_TEST_REPORT.md](./MILESTONE_2_TEST_REPORT.md).

AI analysis, outreach, and conversation summaries use the providers selected by
`AI_PROVIDER_ORDER`. With no setting, the app continues to use Ollama only.
When a provider is unavailable or returns invalid structured output, the next
configured provider is tried. If all providers fail, the API returns an
explicit error and does not save a result. Automated flow tests inject
deterministic test-only providers.

## 6. Database and Docker Compose

- Local development default: SQLite, selected from the training-guide baseline.
- Production target: PostgreSQL.
- Use SQLAlchemy for persistence and Alembic migrations for schema changes.
- The workspace includes an eight-table SQLAlchemy model and Alembic migration in `db/` and `alembic/`. The eight tables are documented in `db/README.md`. The requester confirms approval of the status values, duplicate matching rule, SRS, and API contract.
- `compose.yaml` runs PostgreSQL 16, the FastAPI backend, and the Streamlit frontend. It binds service ports to localhost, reads local credentials from the ignored `.env`, persists PostgreSQL data in a named volume, and applies Alembic migrations when the backend starts.
- To run the full stack, copy `.env.example` to `.env`, set `POSTGRES_PASSWORD` to a URL-safe local value, and run `make up`. The frontend is at `http://127.0.0.1:8501`; the API docs are at `http://127.0.0.1:8000/docs`. `make logs`, `make ps`, `make migrate`, and `make down` provide common operations. `make down` preserves the database volume.
- Containerized Ollama calls default to the host at `http://host.docker.internal:11434`; override `DOCKER_OLLAMA_BASE_URL` in `.env` when needed. Never use the example password outside an isolated local environment.
- GitHub Actions is configured to validate upgrade/check/downgrade on SQLite and PostgreSQL. SQLite tests and PostgreSQL 16 migration/API tests passed locally; a remote GitHub Actions run is not recorded.

For PostgreSQL local development, copy `.env.example` to `.env`, replace the local-only password, and follow the tested command sequence in `db/README.md`. Never commit `.env`.

Docker Compose configuration is present. PostgreSQL 16 was validated in an isolated temporary container; the persistent Compose volume was not created or changed by that check.

## 7. Initial verification checklist

Verified in this workspace on 3 November 2026:

- `python -m pytest db\tests -q` passes 24 tests with one PostgreSQL-only test skipped when `TEST_DATABASE_URL` is unset.
- Tests use synthetic records and a temporary SQLite database; no provider key is needed for test execution.
- API health and Streamlit health checks returned HTTP 200.
- The configured local Ollama model generated two evidence-grounded outreach examples across different industries. This small functional check is not a human quality review.

The Milestone 2 scoring-accuracy target remains unverified because no labeled
outcomes and scoring rubric were available. Docker was unavailable for this
run, so PostgreSQL parity was not rerun. Human review, demo, and Milestone 2
sign-off remain team activities. See
[MILESTONE_2_TEST_REPORT.md](./MILESTONE_2_TEST_REPORT.md).
