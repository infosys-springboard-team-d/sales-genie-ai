# QA-06 — User Acceptance Testing (Round 2)

**Prepared:** 16 December 2026  
**Environment:** Isolated Docker Compose build, localhost only  


## Summary

The Compose-built app is available at `http://127.0.0.1:8501` on the host running the containers. The frontend and backend health checks pass, and the browser reaches the sign-in/request-access screen.

This is setup verification, **not completed UAT**. No real new-user participants, session observations, or acceptance decisions were available in this task. Automated regression tests and an initial page load cannot be represented as human acceptance. In addition, Compose publishes the app on localhost only, so participants on other machines cannot access this instance.

## Round 2 acceptance script

Use new participants who did not take part in the prior UAT round. Create unique, synthetic test accounts; do not put real customer or prospect information into the test database.

| ID | Participant task | Acceptance evidence |
|---|---|---|
| UAT2-01 | Find the access-request flow and submit a request with a unique test email. | Participant can identify the action and sees clear confirmation that approval is required. |
| UAT2-02 | Before approval, attempt to sign in. | The pending-account state is understandable; no protected workspace data is shown. |
| UAT2-03 | After an administrator approves the request, sign in and locate the lead workspace. | Participant reaches the workspace and can identify the main navigation. |
| UAT2-04 | Create a synthetic lead, then find it using the lead search. | Lead saves successfully and is discoverable with the expected details. |
| UAT2-05 | Locate CSV import and attempt a small valid synthetic file. | Participant finds the workflow; import result and any rejected rows are understandable. |
| UAT2-06 | Navigate to the dashboard, refresh, then sign out. | Dashboard renders, refresh does not unexpectedly lose the approved session, and sign-out returns to the sign-in state. |

Do not make AI-generation or live CRM behavior a mandatory acceptance criterion unless the relevant provider configuration is known to be available and the participant has been told that the result may be generated externally. Use only synthetic records.

## Participant scorecard

Complete one row per new participant. Use participant IDs (for example `P1`) rather than names or contact details. Mark an item `Blocked` when the environment or a required integration prevented the task; record a specific observation rather than converting it to a pass.

| Participant ID | Prior product experience | UAT2-01 | UAT2-02 | UAT2-03 | UAT2-04 | UAT2-05 | UAT2-06 | Ease rating (1–5) | Confusing step / defect | Accepted? |
|---|---|---|---|---|---|---|---|---:|---|---|
| Pending | — | Not run | Not run | Not run | Not run | Not run | Not run | — | No participant evidence supplied | Pending |

For each participant, capture task completion, unexpected errors, where assistance was needed, and one short anonymized comment. Acceptance should be decided against the agreed criteria after reviewing any failed or blocked tasks; do not infer acceptance from attendance alone.

## Setup notes for the facilitator

1. The QA-05 badge-copy regression has been fixed. The rebuilt Docker image passed the full regression suite (**91 passed, 0 failed, 0 skipped**).
2. The current stack is localhost-only. Participants must use this same host/browser. If participants are remote, first deploy to an approved staging environment with HTTPS, access controls, and a dedicated database; do not expose this development Compose stack directly.
3. The isolated database has no default administrator. Create one interactively on the host before inviting participants:

   ```sh
   docker compose -p salesgenie-qa0506 exec backend python -m tools.create_admin
   ```

   Keep the admin password out of reports and shared chat. The facilitator should approve the new test accounts from **Access Requests**.
4. Use synthetic account details and remove test data only through the approved QA cleanup process. Do not remove the Compose volume until the results have been saved and the test data is no longer needed.


