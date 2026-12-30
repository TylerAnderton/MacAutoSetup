---
name: seed-test-suites
description: >-
  Pulls session history from NGA mgmt and registers CLI test cases in the
  consumer test-suite run_config shape. Use when turning transcripts into
  fixtures, seeding regression suites, or building inputs for evaluate-cli-fixtures.
---

# Seed test suites

Use-case-agnostic entry for **suite JSON** and **run_config** registration.
This skill lives in the workflow module; LangGraph consumers may keep local
helpers (for example appointment-management `test-suites/helpers/`) during
transition — prefer this skill for new work and cite consumer paths only when
the annex names them.

## Prefer consumer helpers when present

When the consumer already ships working scripts (for example
`seed_test_suites.py` / `compress_test_suites.py`), **run or wrap those** rather
than reimplementing mapping logic in chat. Those helpers often:

- pull session history (once aligned to the history endpoint);
- write suite JSON (`user_messages`, policies, ani/dnis, …);
- attach matched EHR responses as `api_data` from Application Insights
  whenever those traces are available, so `MODE=DEV` can replay the
  session’s backend shape (`api_data` is **required when available**, not
  optional);
- register cases in `run_config.json`.

This skill defines the shared contract and environment; the helper is the
implementation detail until a consumer drops it.

## Pipeline

1. **Transcripts** — pull history payloads (this skill or
   `fetch-session-transcripts` when the user only needs raw JSON saved).
2. **Suite / fixture generation** — map history into CLI input JSON and
   `run_config.json` cases (`id`, `description`, `input_file`; optional
   suite- or case-level `policy`; `api_data` whenever App Insights (or the
   helper) can supply it).
3. **Evaluation** — `evaluate-cli-fixtures` against the seeded inputs.

## Required environment

Same variables as `fetch-session-transcripts` (values never committed):

| Variable | Role |
|---|---|
| `NGA_MGMT_BASE_URL` | QA mgmt base URL |
| `NGA_MGMT_AUTH` | QA `Authorization` header value |
| `NGA_MGMT_BASE_URL_PROD` | Prod mgmt base URL |
| `NGA_MGMT_AUTH_PROD` | Prod `Authorization` header value |

Use the QA pair or the `_PROD` pair for the sessions in play — not a mix.
Use **full network** for mgmt (and App Insights when the helper queries it).
If the sandbox blocks the request, retry with unrestricted network. Do not
echo auth values.

Resolve `customer_id` like `fetch-session-transcripts`: parse from the session
ID first (**last 7 digits** of the second hyphen-separated section), then
prompt → Jira → env → ask. Do not guess across tenants.

## Fetch session history

For each `session_id`, GET only the history endpoint (path constant shared
with `scripts/workflow_catalog.py`):

```text
GET {NGA_MGMT_BASE_URL}/api/session/{session_id}/history?customer_id={customer_id}
Authorization: {NGA_MGMT_AUTH}
```

The history path string is `/api/session/{session_id}/history` (no trailing
slash on the base URL required).

Save raw JSON **outside the git worktree** unless the user names a suite folder
under the consumer's `test-suites/` tree. Never commit session payloads,
tokens, or real PHI/SIP data.

### Out of scope

- Postman collections named `call-reviewer` or `call-readback`
- Embedding tokens in skills or repos

## Register cases (`run_config.json`)

Follow the consumer's documented shape (often `test-suites/run_config.json`
with per-suite `test_cases` and optional suite `policy`). Each case is at
minimum:

```json
{"id": "<case-id>", "description": "", "input_file": "<suite>/<session_id>.json"}
```

- **Case ids** — when the case is for a specific Jira ticket, use that ticket
  key as the id (or include it in `description`). Otherwise use the consumer’s
  suite case-id convention (next free synthetic id). These ids are **suite
  case labels**, not a reason to invent fake Jira keys.
- Write JSON with `json.dumps(..., indent=2, ensure_ascii=False)` so utterances
  keep real Unicode characters (no `\uXXXX` escapes in committed files).
- Map history fields into the CLI input schema the consumer documents
  (messages, metadata, policies). Include `api_data` whenever matched EHR
  responses are available — do not skip it as optional.

When several cases share identical minified policy JSON, the consumer may run an
optional **compress** helper (for example `compress_test_suites.py`) to hoist
policies into `shared_policies/` and set suite- or case-level `policy` pointers.
Mention that helper when policies are large or duplicated; it is not required for
every seed.

## Report

Tell the user:

- suite name and paths written under `test-suites/`;
- new vs updated `run_config` entries;
- whether `api_data` was attached (and why not, if traces were unavailable);
- per-session fetch failures (status only);
- next step: `evaluate-cli-fixtures` with full network.

## Before you call it done

- History was fetched via `/api/session/{session_id}/history` with `customer_id`.
- `run_config.json` reflects new or updated cases; JSON written with
  `ensure_ascii=False`.
- No session JSON or secrets were added outside the user's chosen suite paths.
- Linked skills cited when used: `fetch-session-transcripts`,
  `evaluate-cli-fixtures`.
