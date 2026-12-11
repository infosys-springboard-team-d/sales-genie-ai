# QA-01 — Regression Coverage Gap Audit

**Audit date:** 11 December 2026

**Scope:** Review of the existing regression evidence and identification of behavior not covered by the current automated test run.
**Environment:** Docker Compose backend image; test-only packages were installed in disposable containers and were not added to project dependencies.

## Executive summary

The current test run is broad across backend, database, API, integration, and selected UI logic, but it is not a clean pass:

| Test group | Result |
|---|---:|
| Core suite (`db/tests`, `tests/unit`, `tests/api`, `tests/integration`, `ui/tests`) | 81 passed, 1 failed, 1 skipped |
| Optional model-tool tests | 9 passed |
| **Combined result across both runs** | **90 passed, 1 failed, 1 skipped** |

The failure is a mismatch between the expected and rendered UI badge wording, not evidence by itself of a broken user workflow. The PostgreSQL test was skipped because `TEST_DATABASE_URL` was not configured. **Follow-up:** the Locust load-test gap has since been addressed; see [QA-02 Load Test Report](QA-02_LOAD_TEST_REPORT.md) for the 10/25/50-user results and rerun command.

## Execution and evidence

All Python test commands ran inside disposable Docker backend containers. `pytest-cov` was missing from the backend image, so it was installed only within the temporary test container. The optional model tests were run separately after installing the repository's `requirements-scoring-prototype.txt` there.

Core regression and coverage command:

```sh
docker compose run --rm --no-deps --user root backend sh -c \
  'python -m pip install --quiet pytest-cov && python -m pytest -c tests/pytest.ini db/tests tests/unit tests/api tests/integration ui/tests --cov=api --cov=db --cov=ui --cov-report=term-missing -q'
```

Result: **81 passed, 1 failed, 1 skipped**. The skipped case is `db/tests/test_postgres.py`; that test explicitly skips unless `TEST_DATABASE_URL` points to PostgreSQL.

Optional model-tool test command:

```sh
docker compose run --rm --no-deps --user root backend sh -c \
  'python -m pip install --quiet -r requirements-scoring-prototype.txt && python -m pytest -c tests/pytest.ini tools/test_lead_outcome_model.py tools/test_synthetic_scoring_prototype.py -q'
```

Result: **9 passed**.

### Failure observed

`ui/tests/test_lead_intelligence.py` expects the string `AI-generated · Unverified`; `ui/components.py` currently renders `AI Generated · Unverified`. The hyphen/capitalization difference causes the assertion to fail. Decide which wording is intended and align the assertion and rendered label. This was the only failure in the core run.

### Coverage interpretation

The coverage command printed **65% TOTAL**, but this total includes test modules under `db/tests` and `ui/tests` because those directories live inside the measured Python packages. It should not be reported as a clean application-only coverage percentage. The per-application-module figures still identify clear gaps:

| Application area | Observed coverage | QA interpretation |
|---|---:|---|
| `api/crm.py` | 63% | Many adapter and synchronization branches remain unexecuted in this run. |
| `api/routes/leads.py` | 78% | Several lead, import, and error-handling branches remain unexecuted. |
| `api/routes/crm.py` | 76% | CRM route branches need additional exercised success/failure cases. |
| `api/conversations.py` | 70% | Provider and request edge cases remain. |
| `api/auth.py` | 85% | Main signup/approval/member/admin/logout flow is covered; session and account edge cases need more cases. |
| `ui/client.py` | 38% | Client request and error paths have limited direct coverage. |
| `ui/components.py` | 36% | Only selected component behavior is unit tested. |
| `ui/pages/admin.py`, `conversations.py`, `dashboard.py`, `leads.py`, `outreach.py`, `ui/styles.py` | 0% | No line coverage from the automated run. |
| `db/seed.py` | 0% | Seed behavior has no line coverage from the automated run. |

## Not-covered and follow-up list

| ID | Priority | Gap / current evidence | Recommended QA action |
|---|---|---|---|
| QA-01-A | P1 | **Concurrent load was not tested in the original audit.** The current performance-marked pytest case exercises a single in-process SQLite workflow. | **Closed 11 December 2026:** the Docker Locust harness now runs 10/25/50 users against an isolated PostgreSQL/backend stack. Results and the repeat command are in [QA-02](QA-02_LOAD_TEST_REPORT.md). |
| QA-01-B | P1 | **PostgreSQL parity was not verified in this run.** The existing PostgreSQL integration test skipped because its test database URL was not set. Earlier regression documentation records a PostgreSQL pass, but that is historical evidence, not a result from this audit. | Provision a dedicated test PostgreSQL service, set `TEST_DATABASE_URL` for the backend test container, rerun the PostgreSQL case, and record the database version and migration state. |
| QA-01-C | P1 | **Most UI page behavior is outside automated coverage.** The run covers three lead-intelligence component tests; page modules have 0% coverage. Existing Playwright audit scripts and reports are present, but were not rerun as part of this Docker test run. | Add stable browser checks for the key workflows and rerun them against the current Docker stack. Retain the existing responsive viewport audit as a separate UI check. |
| QA-01-D | P2 | **Authentication edge cases are only partially represented.** The current auth API tests verify signup approval, role escalation rejection, protected access, and logout, but not the complete account/session state matrix. | Add tests for invalid credentials, duplicate signup, rejected/disabled accounts, expired/revoked sessions, and repeated or invalid admin-review actions. |
| QA-01-E | P2 | **External AI calls are not covered by ordinary regression tests.** Provider tests mock the shared outbound HTTP adapter. The older performance report records local CPU AI calls at 38.18 seconds for analysis and 86.70 seconds for outreach, but those are not concurrent-load measurements. | Keep deterministic mocked-provider tests for app throughput; measure real provider/model latency separately with bounded requests and clearly label the provider, model, and hardware. |
| QA-01-F | P2 | **Live Salesforce/HubSpot behavior is not verified.** Adapter mapping and route behavior are tested with fakes/stubs, not against CRM sandbox accounts or live network conditions. | Add opt-in sandbox integration checks for authentication, API errors, rate limits, and partial synchronization; never use production CRM data for load tests. |
| QA-01-G | P2 | **Seed script behavior is untested.** `db/seed.py` has 0% coverage in the current run. | Add an isolated-database test that checks deterministic/repeatable seeding and that expected records satisfy current constraints. |
| QA-01-H | P2 | **The UI badge regression test is stale or the UI wording changed without updating its test.** The mismatch is described above. | Confirm the intended user-facing copy and update the code or assertion, then rerun `ui/tests/test_lead_intelligence.py`. |
| QA-01-I | P3 | **Historical reports are not a current regression signal.** `tests/reports/REGRESSION_TEST_REPORT.md`, `COMPLETE_TEST_REPORT.md`, and the UI audit reports are dated 5 December 2026 and describe a smaller/different run. | Keep this audit as the current result; update historical reports only when their original results are intentionally superseded. |

The optional model-tool suite did pass when run with its optional dependencies. Its tests validate data preparation/training utilities; they do not establish that the lead-outcome model is integrated into the production application.

## Source references

- [Regression test report](../tests/reports/REGRESSION_TEST_REPORT.md)
- [Complete test report](../tests/reports/COMPLETE_TEST_REPORT.md)
- [Performance report](../tests/reports/PERFORMANCE_TEST_REPORT.md)
- [API and security tests](../tests/api/test_api_and_security.py)
- [Authentication tests](../tests/api/test_auth.py)
- [Workflow integration test](../tests/integration/test_workflows_and_perf.py)
- [PostgreSQL integration test](../db/tests/test_postgres.py)
- [UI lead-intelligence tests](../ui/tests/test_lead_intelligence.py)
- [UI lead-intelligence renderer](../ui/components.py)
