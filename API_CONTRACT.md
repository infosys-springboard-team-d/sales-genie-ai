# SalesGenie AI — API Contract

**Status:** Milestone 1 contract approved per requester confirmation on 24 October 2026; Milestone 2 endpoints added 29 October 2026 and awaiting team review/sign-off

**Version:** 0.1

**Prepared:** 15 October 2026

**Base path:** `/api/v1`
**Related specification:** [SRS.md](./SRS.md)

> The requester confirmed that all team members signed and approved the API contract. Individual names and signature references were not supplied here. The API is intended for local development; it must not be publicly exposed with real lead data before an authentication/security design is implemented and reviewed.

## 1. Conventions

- JSON request and response bodies use `application/json`, except CSV upload.
- Identifiers are integer `lead_id` values.
- Timestamps are ISO 8601 UTC strings.
- Unknown fields and invalid values return a validation error; they are not silently ignored.
- List endpoints return stable pagination metadata.
- Errors use the common envelope below.

### 1.1 Error response

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request contains invalid fields.",
    "details": [
      {"field": "email", "message": "Must be a valid email address."}
    ]
  }
}
```

`details` may be an empty array when there are no field-specific details. Do not return secrets, provider credentials, stack traces, or internal database details.

## 2. Lead schema

```json
{
  "lead_id": 123,
  "company_name": "Example Systems",
  "industry": "Software",
  "contact_name": "Jordan Lee",
  "email": "jordan@example.com",
  "phone": "+1-555-0100",
  "lead_status": "New",
  "created_at": "2026-10-15T12:00:00Z",
  "updated_at": "2026-10-15T12:00:00Z"
}
```

`company_name` is required. Other contact/company fields are optional and nullable. The server owns `lead_id`, `created_at`, and `updated_at`; clients must not set them. Blank optional text fields are normalized to null.

Implemented draft `lead_status` values: `New`, `Contacted`, `Qualified`, `Proposal`, `Won`, and `Lost`. Backend and database owners must confirm these values before production use.

## 3. Milestone 1 endpoints

### 3.1 Create lead

`POST /api/v1/leads`

Request:

```json
{
  "company_name": "Example Systems",
  "industry": "Software",
  "contact_name": "Jordan Lee",
  "email": "jordan@example.com",
  "phone": "+1-555-0100"
}
```

Response: `201 Created`, body is the created Lead schema.

Errors: `400` validation failure; `409` duplicate detected using the current draft rule.

### 3.2 List, search, and filter leads

`GET /api/v1/leads`

Query parameters:

| Name | Type | Default | Meaning |
|---|---|---:|---|
| `q` | string | none | Case-insensitive search over company, contact, email, and industry |
| `status` | string | none | Filter by an allowed lifecycle status |
| `page` | integer ≥ 1 | `1` | Page number |
| `page_size` | integer 1–100 | `20` | Maximum records in the page |

Response: `200 OK`.

```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 0
}
```

### 3.3 Retrieve lead

`GET /api/v1/leads/{lead_id}`

Response: `200 OK`, body is the Lead schema. Unknown ID: `404 Not Found`.

### 3.4 Update lead

`PATCH /api/v1/leads/{lead_id}`

Request contains one or more editable fields from `company_name`, `industry`, `contact_name`, `email`, and `phone`. `lead_id`, timestamps, and `lead_status` are not editable through this endpoint.

Response: `200 OK`, body is the updated Lead schema. Unknown ID: `404`; invalid fields: `400`.

### 3.5 Update lifecycle status

`PATCH /api/v1/leads/{lead_id}/status`

Request:

```json
{"lead_status": "Qualified"}
```

Response: `200 OK`, body is the updated Lead schema. Unknown ID: `404`; unsupported status: `400`.

### 3.6 Import CSV

`POST /api/v1/leads/import`

Content type: `multipart/form-data`; field name: `file`. CSV header names: `company_name`, `industry`, `contact_name`, `email`, `phone`, `lead_status`. `company_name` is required; if `lead_status` is omitted, it defaults to `New`.

Uploads must be UTF-8 CSV, at most 5 MiB and 10,000 data rows, with unique supported headers.

Import is all-or-nothing. If any row is invalid or duplicated, none of the valid rows in that file are created. The batch result is still persisted with status `failed` and its duplicate/invalid counts.

Response: `200 OK`.

```json
{
  "created": 2,
  "duplicates": 0,
  "rejected": 0,
  "committed": true,
  "duplicate_rows": [],
  "rolled_back_rows": [],
  "row_errors": []
}
```

When the file is rejected, `created` is always zero and `committed` is false. `duplicate_rows` and `rolled_back_rows` contain CSV row numbers (header is row 1); `row_errors` gives duplicate/invalid row details. Valid rows rolled back due to another row's error are not classified as created or rejected. Therefore, `created + duplicates + rejected + len(rolled_back_rows)` equals the nonblank data-row count. `committed` is true only when all nonblank rows passed and were committed.

The approved duplicate rule is normalized email when present, otherwise normalized company name plus contact name. For a no-email incoming row, the fallback check also finds a matching existing lead with an email. For rows within the same CSV, email comparisons use the normalized email; no-email rows use the normalized company/contact pair.

### 3.7 Analyze a lead's company

`POST /api/v1/leads/{lead_id}/analysis`

Request:

```json
{
  "context": "Optional user-supplied company or industry notes."
}
```

`context` is optional. The first milestone uses saved lead fields and supplied context; live web research is not promised by this contract.

Response: `201 Created`.

```json
{
  "analysis_id": 456,
  "lead_id": 123,
  "summary": "Concise generated summary.",
  "potential_needs": ["Example need"],
  "opportunities": ["Example opportunity"],
  "qualification": {
    "score": 80,
    "rationale": "Estimated qualification score based on available lead details and analysis signals; not a predicted conversion probability.",
    "factors": {
      "industry_provided": 15,
      "contact_identified": 15,
      "email_available": 15,
      "phone_available": 10,
      "analysis_summary_available": 10,
      "potential_needs_identified": 15,
      "opportunities_identified": 0
    }
  },
  "created_at": "2026-10-15T12:05:00Z"
}
```

The analysis must be persisted and linked to the requested lead. `qualification.score` is an integer from 0 to 100. Milestone 1 uses an explainable completeness/analysis-signal heuristic; the rationale and factor contributions are returned and persisted. This is not a predicted conversion probability. The requester reports team approval of the 20-case synthetic evaluation set and rubric, 20/20 manageable Ollama flows, and a human accuracy score of 20/20 (100%, meeting the >=95% target). Reviewer identity and per-case review notes were not supplied; see `MILESTONE_1_TEST_REPORT.md` for evidence qualifications.

Errors: `404` unknown lead; `422` invalid request; `502` configured AI providers unavailable or returned invalid output; `503` missing provider configuration or database unavailability. Provider failures must be explicit and must not create a success-shaped analysis record. The default configuration uses the local Ollama server at `OLLAMA_BASE_URL` and model `OLLAMA_MODEL` (`llama3.2:latest` by default). `AI_PROVIDER_ORDER` can opt into Google AI and/or xAI before Ollama fallback; hosted providers receive lead details or transcripts used in the request.

### 3.8 Retrieve the latest saved analysis

`GET /api/v1/leads/{lead_id}/analysis`

Response: `200 OK`, body is the latest analysis schema. Unknown lead: `404`; no analysis exists: `404` with code `ANALYSIS_NOT_FOUND`.

## 4. Milestone 2 endpoints

### 4.1 Generate and save an outreach draft

`POST /api/v1/leads/{lead_id}/outreach-drafts`

Request:

```json
{
  "draft_type": "email",
  "tone": "professional",
  "length": "medium",
  "goal": "Start a relevant sales conversation",
  "pain_points": ["Manual reporting"]
}
```

`draft_type` is `email` or `message`; `tone` is `professional`, `friendly`,
`concise`, or `persuasive`; `length` is `short`, `medium`, or `long`. The goal
is required and at most 500 characters. There may be up to 10 user-supplied
pain points, each at most 500 characters. Provider output is stored as a draft
linked to the requested lead:

```json
{
  "draft_id": 25,
  "lead_id": 123,
  "draft_type": "email",
  "content": "Subject: A reporting idea\n\nHello Jordan, ...",
  "created_at": "2026-10-29T12:05:00Z"
}
```

The content is generated for human review and is never sent by the API.
Provider errors return the common error envelope (`502 AI_PROVIDER_ERROR` or
`503 AI_PROVIDER_NOT_CONFIGURED`) and do not save a draft. Unknown lead: `404`.

### 4.2 List and edit saved outreach drafts

- `GET /api/v1/leads/{lead_id}/outreach-drafts` returns up to 100 drafts, newest first; an empty list means no draft has been saved.
- `PATCH /api/v1/outreach-drafts/{draft_id}` accepts `{"content":"..."}` to save user edits. Blank content is invalid; unknown draft: `404`.

The UI can open an email draft in the user's local email client through a
`mailto:` link. The user must review recipient and content and choose whether
to send it. There is no email-delivery integration.

### 4.3 Calculate and retrieve a lead score

- `POST /api/v1/leads/{lead_id}/scores` calculates and saves a 0–100 estimate and recommendation.
- `GET /api/v1/leads/{lead_id}/scores/latest` returns the latest Milestone 2 score; no saved score: `404 SCORE_NOT_FOUND`.

The response contains `score`, a `low`/`moderate`/`high` score label, the
factor contributions (`fit`, `engagement`, `intent`, `decision_readiness`),
the rationale, and a persisted recommendation (`action`, `timing`, `channel`,
and `rationale`). The current score is a transparent rule-based estimate, not
a calibrated conversion probability. The workbook's 85% accuracy target
requires an agreed labeled evaluation set; no such set or rubric is currently
available, so the target has not been validated.

The current provisional weights total 100 points: fit (0–25) awards points for
industry and an analyzed opportunity; engagement (0–25) uses activities
recorded in the previous 30 days and lifecycle contact status; intent (0–25)
uses analyzed needs/opportunities and saved conversation summaries; decision
readiness (0–25) uses contact completeness and lifecycle stage. Labels are
`low` below 40, `moderate` from 40 through 69, and `high` at 70 or above.
These weights and thresholds require team review against the scoring rubric
before the 85% accuracy target can be assessed.

### 4.4 Record and list lead activities

- `POST /api/v1/leads/{lead_id}/activities` accepts an `activity_type` of `call`, `email`, `meeting`, `reply`, or `note`, with optional details (at most 2,000 characters).
- `GET /api/v1/leads/{lead_id}/activities` returns up to 100 activities, newest first.

Activity entries are user-recorded; generating or opening an outreach draft
does not imply it was sent or count as engagement.

## 5. Later module endpoint proposals

These endpoints belong to later milestones and require detailed contracts before implementation.

| Module | Proposed endpoint | Milestone |
|---|---|---|
| Conversation summary | `POST /api/v1/leads/{lead_id}/conversation-summaries` | 3 |
| CRM integration | Vendor-specific integration routes to be agreed | 3 |
| Dashboard analytics | `GET /api/v1/analytics/summary` | 4 |

## 6. Proposed persistence mapping

The eight-table schema keeps the six domain resources below and adds import-batch
and agent-run operational metadata. The database implementation and migration
are in the workspace `db/` and `alembic/` directories. The requester confirms
team approval of this contract and the selected status and duplicate policies.

| Resource | Table | Important fields |
|---|---|---|
| Lead | `leads` | `lead_id`, company/contact fields, `lead_status`, timestamps |
| Analysis | `company_insights` | `analysis_id`, `lead_id` foreign key, result fields, `created_at` |
| Score | `lead_scores` | `score_id`, `lead_id` foreign key, score, rationale, timestamp |
| Outreach draft | `outreach_drafts` | draft ID, `lead_id` foreign key, type, content, timestamp |
| Activity | `activities` | activity ID, `lead_id` foreign key, type, details, timestamp |
| Conversation summary | `conversation_summaries` | summary ID, optional `lead_id` foreign key, summary, key points, actions, timestamp |
| CSV import batch | `import_batches` | Batch ID, status, created/duplicate/rejected counts, row errors, timestamps |
| Agent workflow run | `agent_runs` | Run ID, optional `lead_id`, workflow/status/timing, checkpoint reference, safe error code |

Use database migrations for schema changes. The precise JSON/list storage representation must be tested against both the selected SQLite development configuration and PostgreSQL production configuration.

## 7. Shared decisions to close before coding

1. Approve lifecycle values and duplicate matching rule.
2. Confirm CSV UTF-8 encoding and maximum file/row limits.
3. Approve the transparent estimated qualification rubric (not a conversion prediction).
4. Approve `AI_PROVIDER_ORDER`, hosted-data handling, and provider timeout/fallback policy.
5. Approve lead/analysis response types with the Streamlit consumer.
6. Review the FastAPI-generated OpenAPI document at `/openapi.json` whenever endpoint behavior changes.
