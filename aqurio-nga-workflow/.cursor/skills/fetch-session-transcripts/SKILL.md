---
name: fetch-session-transcripts
description: >-
  Fetches NGA Session history JSON from mgmt for session IDs found in a prompt
  or Jira ticket and saves raw payloads where the user chooses. Use when a
  session_id appears in the prompt or a Jira ticket, when debugging a call from
  mgmt session data, or when the user asks to pull session transcripts.
---

# Fetch session transcripts

Pull NGA Session **history** JSON for one or more session IDs and save the raw
response to a directory the user names. Requires full network. No redaction
pipeline (synth / non-prod payloads only unless the user explicitly needs a
prod session and has prod credentials).

## Trigger

Run this skill whenever a `session_id` is relevant:

- the user lists session IDs in the prompt; or
- a Jira key is present and session IDs may be in the ticket.

If a Jira key is present but no session IDs yet: fetch the ticket via the
Atlassian MCP (issue body and comments), then scan the description and
comments for session IDs. Stop and ask if none are found.

Skills that do intake or planning (`plan-a-change` and peers) must run this
skill and save transcripts whenever session IDs appear **before** intake or
planning continues.

## Required environment

Values live in a local `.env` (never committed). Keep **both** QA and prod
pairs available; export or select the pair that matches the sessions in play.

| Variable | Role |
|---|---|
| `NGA_MGMT_BASE_URL` | QA mgmt base URL (no trailing slash required) |
| `NGA_MGMT_AUTH` | QA Authorization header value, used as-is |
| `NGA_MGMT_BASE_URL_PROD` | Prod mgmt base URL |
| `NGA_MGMT_AUTH_PROD` | Prod Authorization header value, used as-is |

For each fetch, use the QA pair or the `_PROD` pair — not a mix. Prefer QA for
routine defects; use prod when the session IDs are prod.

If the chosen base URL or auth is missing or empty, stop with a clear message
naming the missing variable. Do not invent a URL or token. Do not echo auth
values.

## Resolve customer_id

`customer_id` is required as a query parameter. It is always embedded in the
NGA session ID. Resolve in this order:

1. **Parse from the session ID** — session IDs look like
   `2468135790-000000000004567890-SR-000-000000000000XYZ111-AABBCCDD`
   (synthetic). The second hyphen-separated section is a zero-padded numeric
   field; the **last 7 digits** of that section are the `customer_id`
   (example: `…04567890…` → `4567890`). Constants live in
   `scripts/workflow_catalog.py` (`SESSION_ID_EXAMPLE`,
   `SESSION_ID_CUSTOMER_ID_PARSE_HINT`, `SESSION_ID_CUSTOMER_ID_EXAMPLE`).
   Never paste real session IDs or payloads into this skill.
2. Explicit value in the prompt (only if parse failed)
3. Value found on the Jira ticket (description or comments)
4. Already set in the environment for this thread
5. **Ask the user** — last resort; do not guess across tenants

## Where to save

Ask whether to save the transcripts and, if so, for an absolute directory
path. Create that directory (and any `Sessions` subdirectory the user wants)
only if they ask for it.

Do not write session JSON into the git worktree. Never commit these files.

## Fetch (history endpoint only)

For each session ID, GET only (path constant also in `scripts/workflow_catalog.py`
as `SESSION_HISTORY_PATH`):

```text
GET {NGA_MGMT_BASE_URL}/api/session/{session_id}/history?customer_id={customer_id}
Authorization: {NGA_MGMT_AUTH}
```

Example with curl for **QA** (swap in `NGA_MGMT_BASE_URL_PROD` /
`NGA_MGMT_AUTH_PROD` for prod). Do not paste tokens into chat or the repo.
`{save_dir}` is the directory the user named:

```bash
base="${NGA_MGMT_BASE_URL%/}"
curl -sS -f \
  -H "Authorization: ${NGA_MGMT_AUTH}" \
  "${base}/api/session/${session_id}/history?customer_id=${customer_id}" \
  -o "${save_dir}/${session_id}.json"
```

Save the **raw JSON** body as a file named safely from the session id
(for example `<session_id>.json`). On HTTP or network failure for an id,
record the failure and continue with the remaining ids.

Do **not** fall back to the non-history single-session GET (path without
`/history`).

### Out of scope

- List-sessions or search endpoints
- Embedding a Postman collection or any token in the skill or repo
- Redaction of the payload

## Related

Suite/fixture generation from saved transcripts: `seed-test-suites`. Evaluating
generated suites: `evaluate-cli-fixtures`.

## Report

Tell the user:

- which environment base URL was used (QA vs prod host only — never the token);
- absolute paths written (or that nothing was saved, if they declined);
- per-id failures (status or error summary only);
- remind them not to commit session JSON to git.

Never print the auth token or any Authorization header value.

## Before you call it done

- Every requested session ID was fetched or reported as failed.
- If the user chose a save directory, raw JSON files exist only there — never
  under the git worktree.
- No session JSON, token, or Postman collection was added to the git worktree.
