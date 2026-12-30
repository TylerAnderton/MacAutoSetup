---
name: add-a-backend-call
description: >-
  Adds or changes a call from the agent graph to the EHR — the handler that makes
  it, the vendor clients and mock behind it, and the routing over whether it
  worked. Use when wiring a new EHR operation, changing a payload, handling a
  new failure, or when a backend error leaves the caller stuck.
---

# Adding a backend call

Every EHR call follows one shape. `SubmitCancel` + `CancelRoute` in
`agents/<agent>/sub_agents/cancel.py` is the shortest complete example; copy its
structure.

```
ToolHandler.call  ─ emit_status(canned line) ─ await AsyncEHRService(state).<op>(…)
                  ─ write <group>.<op>_success = True | False
RouteHandler.call ─ True  → next step
                  ─ False → transfer_handoff_agent_api_submit_failure
                  ─ None  → "end"
```

## The layers

| Layer | File | Rule |
|---|---|---|
| Contract | `agents/<agent>/integration/base_ehr.py` (`BaseEHRService`) | Every operation is declared here first |
| Vendor clients | `agents/<agent>/integration/async_<vendor>_ehr.py` | One per vendor; shared HTTP and redaction in `standalone_http.py` |
| Selection | `agents/<agent>/integration/ehr_factory.py` | `AsyncEHRService(state)` picks by `policy.integrations[0].id`; `MODE=DEV` always returns the mock |
| Mock | `agents/<agent>/integration/mock_ehr.py` (`AsyncMockEHRService`) | Must implement the operation too, or `MODE=DEV` and the tests break |

## Steps

1. Declare the operation on `BaseEHRService`, then implement it on every
   `async_<vendor>_ehr.py` in `EHR_BY_INTEGRATION_ID`, on
   `AsyncDefaultEHRService` (the default), and on `AsyncMockEHRService`.
2. Call it from an `async def call` with `await`. Say something first with
   `self.emit_status(Settings.get_message(...))` if it can take seconds.
3. Record success **and** failure in the state group. A client that raises
   instead of returning a failure skips the failure branch entirely — return a
   failure payload, or catch and record it in the handler.
4. Route both outcomes. Failure goes to
   `transfer_handoff_agent_api_submit_failure` (or `…_api_no_availability`
   when there is nothing to offer), never back to the node the caller came
   from.
5. Add KPIs for each destination (`change-the-kpis`).

## Security, tenancy, PHI

- Credentials come from `ClinicConfig` / `ehr_credentials_for` (env
  `EHR_INTEGRATION_CONFIG`), keyed by the call's integration id. Never from the
  caller, never hard-coded, never logged.
- The clinic is the policy's, not the caller's: a `customer_id` or location
  from conversation text is a tenant mix-up bug.
- Payloads carry PHI. Log ids and status codes only; pass bodies through
  `redact_payload` if anything must be logged. No `print` of a payload.
- Build URLs with `path_token` so caller-derived values cannot change the
  path.

## Before you call it done

```bash
pytest tests/unit/test_ehr_factory.py tests/unit/test_standalone_ehr.py tests/unit/test_mock_ehr_vendor.py -q
pytest tests/unit -q --tb=short
```

Mock the client with `AsyncMock`, and test three cases: success, a failure
payload, and a raised transport error — each asserting the route key.
