# Google Model and Provider Cascade Integration Report

**Review date:** 3 December 2026  
**Scope:** Repository changes for Google AI integration and ordered model-provider fallback.

## Executive summary

The project now supports Google AI through a shared OpenAI-compatible chat
adapter and includes Google in a configurable provider chain alongside xAI and
Ollama. The same chain is wired into company analysis, outreach generation,
and conversation summarization. The cascade advances when a provider returns
a recognized provider or output-validation error, and returns the first valid
result. If every configured provider fails, the operation raises an explicit
domain-specific error.

The feature is covered by targeted mocked tests. Those tests passed in this
review. No live request was made to Google AI or another hosted provider, so
network access, account/model availability, quotas, and live response
compatibility are not verified here.

## Changes reviewed

### Shared model adapter

[`api/model_provider.py`](../api/model_provider.py) introduces shared provider
configuration and HTTP request handling:

- Google and xAI use OpenAI-compatible chat-completion request/response
  handling; Ollama retains its native `/api/chat` format.
- Hosted requests use bearer-token authorization, JSON response mode, a
  provider-specific token-limit field, and a 180-second default timeout.
- The response content is extracted from the relevant provider response
  shape. Transport, HTTP, invalid-JSON, and empty-content failures become a
  shared provider-call error.
- API keys are excluded from `ChatProviderConfig`'s representation.

Google's configured endpoint is
`https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`.
The default model is `gemini-4-hydrogen`; both can be changed through
configuration where supported. This review did not independently verify the
live availability of that model or endpoint.

### Provider configuration

[`api/ai_provider_factory.py`](../api/ai_provider_factory.py) reads
`AI_PROVIDER_ORDER`, recognizes `google`, `xai`, and `ollama`, and creates the
configured provider instances for all three AI operations.

- If `AI_PROVIDER_ORDER` is absent, the code defaults to Ollama only.
- An explicit order is used as the sequence of attempts. Empty, duplicate, or
  unsupported provider lists are rejected.
- A listed hosted provider with a missing API key, or an empty configured model
  name, is skipped with a warning.
- If no usable providers remain, startup configuration raises an explicit
  configuration error.
- The example environment configuration opts in to
  `google,xai,ollama`; this differs intentionally from the code's Ollama-only
  default.

Relevant environment variables include `GOOGLE_API_KEY`, `GOOGLE_AI_MODEL`,
`XAI_API_KEY`, `XAI_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, and
`AI_PROVIDER_ORDER`.

### Cascade and application wiring

[`api/provider_cascade.py`](../api/provider_cascade.py) implements a shared
sequential cascade and typed wrappers for analysis, outreach, and conversation
summarization. It logs provider failures, tries the next provider, and stops
on the first success. If the chain is exhausted, it raises the corresponding
analysis, outreach, or conversation provider error and identifies the
providers attempted.

[`api/analysis.py`](../api/analysis.py),
[`api/outreach.py`](../api/outreach.py), and
[`api/conversations.py`](../api/conversations.py) now use the shared adapter,
while retaining each operation's prompt, structured output model, and
operation-specific validation. A malformed or incomplete model response is
converted to a provider error, allowing the cascade to continue.

[`main.py`](../main.py) installs the configured cascades when providers are
not injected by the caller. Fully injected analysis, outreach, and
conversation providers continue to bypass default cascade construction.

### Documentation and tests

Provider configuration and hosted-data handling are described in
[`README.md`](../README.md), [`DEVELOPMENT_SETUP.md`](../DEVELOPMENT_SETUP.md),
[`API_CONTRACT.md`](../API_CONTRACT.md), [`SRS.md`](../SRS.md), and
[`.env.example`](../.env.example). The docs note that lead details and
transcripts are sent to hosted services when those providers are enabled.

[`db/tests/test_ai_provider_cascade.py`](../db/tests/test_ai_provider_cascade.py)
covers provider ordering and defaults, missing keys, invalid configuration,
analysis fallback and exhaustion, hosted authorization, and JSON-mode request
construction. Existing analysis and outreach provider tests were also included
in the targeted verification below.

## Data handling and operational notes

- Enabling Google or xAI can send lead details, outreach context, or transcript
  content to the selected hosted provider. Only configure hosted credentials
  when that transfer is approved for the data involved.
- Credentials are read from environment variables; the example file contains
  empty placeholders. Keep real credentials in the ignored local environment
  file rather than source control.
- The fallback applies to provider-call errors, including invalid structured
  output. Other unexpected programming errors are not silently treated as
  provider failures.
- There is no live-provider health check or live response validation in this
  review; mocked tests do not establish service availability or output quality.

## Verification

Command:

```text
PYTHONPATH=. pytest -q db/tests/test_ai_provider_cascade.py db/tests/test_analysis_provider.py db/tests/test_outreach_provider.py
```

Result: **19 passed**.

## Overall assessment

The reviewed changes provide a cohesive integration path: shared request
handling, explicit provider configuration, and ordered fallback across all
three AI-backed operations. The checked-in test evidence supports the
configuration and mocked request behavior. Live Google service compatibility,
model access, and real-world content quality remain unverified and should not
be inferred from this report.
