---
name: onboard-a-site
description: >-
  Brings a new site or integration onto the shared LangGraph agent — the
  integration id, the vendor client, credentials per environment, the policy,
  and a CLI fixture that proves the flows. Use when adding a site, a new EHR
  vendor, a new integration id, or when a site falls back to the default EHR.
---

# Onboarding a site
The graph is shared; a site is **policy + integration**. Code changes only
when the site brings an EHR vendor the graph does not speak yet.

## How a call finds its site

1. `policy_lookup` loads the site policy (production: list-manager v2 via
   stream `policy.policy_mode` and `POLICY_URL_BASE_PROD` / `POLICY_URL_BASE_QA`;
   CLI: the fixture's `policies`).
2. `policy.integrations[0].id` picks the client in
   `agents/<agent>/integration/ehr_factory.py` via `EHR_BY_INTEGRATION_ID`. An
   unknown id silently uses `AsyncDefaultEHRService` — the first thing to check
   when a site "works" but talks to the wrong backend.
3. Credentials for that id come from `EHR_INTEGRATION_CONFIG` (JSON keyed by
   integration id) through `ClinicConfig`. Unknown ids and `default` use the
   Integration Hub client, whose URL/vendor/token live in the `default` block.

## Existing vendor, new site

1. The policy (names, languages, allowed intents, transfer profiles,
   appointment types, insurance handling) goes in the policy service, not in
   code.
2. Add its credentials block to `EHR_INTEGRATION_CONFIG` for each environment
   on the Function App (CI does not write this setting). Locally, your `.env`
   (never committed).
3. Add a fixture: `tests/<fixtures>/<site>/input.json`, and flows under
   `tests/<fixtures>/<site>/<flow>/NNN.json` or site-root `input.json` (see
   `tests/<fixtures>/<site>/`; never `tickets/` or an `input/` subdirectory).

## New vendor

1. `agents/<agent>/integration/async_<vendor>_ehr.py`: an adapter class that maps
   vendor payloads onto the shapes `lookup_family` / `lookup_availability`
   return today, and a client implementing every `BaseEHRService`
   operation. Prefer an existing vendor adapter in the consumer package as the
   complete example;
   reuse `standalone_http.py` (`ClinicConfig`, `json_headers`, `path_token`,
   `redact_payload`).
2. Register the id in `EHR_BY_INTEGRATION_ID`.
3. Everything in `add-a-backend-call` applies — failure branches, no PHI in
   logs, credentials only from config.

## Fixtures

Synthetic only: made-up patients, and `ani` / `dnis` that are not a real
subscriber's number. `customer_id` in the fixture must match the policy it
carries.

## Before you call it done

```bash
pytest tests/unit/test_ehr_factory.py tests/unit/test_standalone_ehr.py tests/unit/test_policy_integration.py -q
pytest tests/unit -q --tb=short
python app.py tests/<fixtures>/<site>/input
```

Add a `test_ehr_factory.py` case asserting the new id resolves to the new
client (and that `MODE=DEV` still returns the mock), and adapter tests over
recorded, scrubbed payloads.
