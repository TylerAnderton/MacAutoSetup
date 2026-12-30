---
name: understand-the-tests
description: >-
  Explains how the agent test suite is organised, how it drives async handlers
  without a real model or EHR, and exactly what CI runs. Use when a test
  fails, when adding a test for a change, or when deciding which test file a
  change belongs in.
---

# Understanding the tests

## What CI runs

GitLab `test:pytest` and `test:lint` live in the shared graph-deploy pipeline
included by `.gitlab-ci.yml`, on every branch and MR; deploy jobs need both.

```bash
pytest tests/unit -q --tb=short
python -m compileall -q -f agents app.py app_config.py function_app.py
pyright
```

## Where a test goes

| Area | Start with |
|---|---|
| Graph shape, entry, resume | `tests/unit/test_graph_compile.py`, `tests/unit/test_route_entry.py`, `tests/unit/test_graph_state_lifecycle.py` |
| State groups and reducers | `tests/unit/test_state_reducers.py`, `tests/unit/test_reset.py` |
| A sub-agent's handlers and routes | `tests/unit/test_auth_tools_routes.py`, `tests/unit/test_hemihy_followup.py`, `tests/unit/test_intake_sole_patient.py`, `tests/unit/test_insurance_gate.py` |
| Prompts and language | consumer prompt/language unit tests (names from the annex / package; often `tests/unit/test_prompt.py`, `test_language_forwarding.py`, `test_language_select.py`) |
| Policy gates | `tests/unit/test_intent_businessrule.py`, `tests/unit/test_policy_integration.py`, `tests/unit/test_policy_service.py` |
| EHR clients | `tests/unit/test_ehr_factory.py`, `tests/unit/test_standalone_ehr.py`, `tests/unit/test_mock_ehr_vendor.py` |
| Transfers | `tests/unit/test_transfer_handoff.py` |
| KPIs | `tests/unit/test_kpi_state_paths.py` |
| Hosts, streaming, auth, checkpoints | `tests/unit/test_streaming_runtime.py`, `tests/unit/test_fastapi_auth.py`, `tests/unit/test_checkpointer_backend.py` |
| CLI and inspect | `tests/unit/test_run_cli.py`, `tests/unit/test_inspect_state.py` |
| Skills and rules | `tests/unit/test_skills.py` |

## How a handler is driven

- **State**: `make_state(**groups)` from `tests/support.py` builds a real
  `AgentState` with reducers; `family_payload` / `patient` build EHR lookups;
  `load_default_policy` is the default clinic policy.
- **Async**: there is no pytest-asyncio. Call
  `asyncio.run(handler.call(state, {}))`.
- **The model**: replace `handler.model.ainvoke` with an `async def` that
  returns a scripted `AIMessage` (see `_stub_model` in
  `tests/unit/test_auth_tools_routes.py`). Include `tool_calls` to drive a
  tool route.
- **The EHR**: patch the client with `AsyncMock`, or run under `MODE=DEV`
  for the mock.
- **Routes** are sync: `route.call(state, {})` returns the key.

## A test that can fail

Assert the outcome the change exists for — the route key, the state field,
the KPI names — and the case that must not take it. "It returned something"
passes a broken agent. Before trusting a new test, break the code it covers
once and watch it fail.

No live OpenAI, EHR, Azure, or Langfuse calls, and no real patient data or
telephone numbers in fixtures.
