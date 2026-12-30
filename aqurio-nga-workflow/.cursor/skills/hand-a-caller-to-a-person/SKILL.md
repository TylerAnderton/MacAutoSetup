---
name: hand-a-caller-to-a-person
description: >-
  Changes how and why the agent transfers a caller to staff — the reasons,
  what is said for each, what is recorded, and when a hand-off ends the call.
  Use when adding a transfer reason, changing hand-off wording, or when a
  caller who asked for a person was not transferred.
---

# Handing a caller to a person

## How a transfer runs

1. **Detected.** `detect_transfer` is bound on every speaking node. Each tool
   route checks `has_detect_transfer(state)` first and sends the call to
   `detect_transfer_tools`.
2. **Captured.** A `transfer_handoff_agent*` node (`TransferHandoffAgent` and
   its subclasses in `agents/<agent>/sub_agents/transfer.py`) makes the model call
   `transfer_to_agent` to record `transfer_reason` / `transfer_summary`. If the
   model does not, `fallback_handoff_record` writes one from
   `_HANDOFF_FALLBACK_RECORD`.
3. **Spoken and handed off.** `transfer_agent` (a `TransferHandler`) says the
   line and performs the transfer. Its `postprocess` picks
   `policy.transfer_profiles` by `transfer.handoff_variant` (else `default`),
   then emits `transfer` with `transfer_profile` and `transfer_tn`. When the
   office is closed and the policy's off-hours handling is `end`,
   `transfer_end_call_agent` speaks the closed line and ends the call instead
   (`transfer_profile = "end"`).

## One reason, one node

Each reason is a subclass that changes only `name` and `handoff_variant`:

| Node | `handoff_variant` | When |
|---|---|---|
| `transfer_handoff_agent` | `caller_requested` | The caller asked |
| `transfer_handoff_agent_policy_intent_disabled` | `policy_intent_disabled` | Clinic turned the intent off |
| `transfer_handoff_agent_policy_window_violation` | `policy_window_violation` | Outside the booking window |
| `transfer_handoff_agent_policy_intent_unsupported` | `policy_intent_unsupported` | Emergency, billing, records, … |
| `transfer_handoff_agent_api_submit_failure` | `api_submit_failure` | The EHR call failed |
| `transfer_handoff_agent_api_no_availability` | `api_no_availability` | Nothing to offer |

## Adding a reason

1. Subclass `TransferHandoffAgent` in `transfer.py` with a new `name` and
   `handoff_variant`.
2. Give the variant words in `agents/<agent>/sub_agents/prompts/transfer.py`:
   both `_handoff_variant_guidance` (what to record) and
   `_spoken_variant_guidance` (what to say). A variant missing there falls back
   to `caller_requested` wording — plausible and wrong.
3. Add a fallback record to `_HANDOFF_FALLBACK_RECORD`.
4. Register the node in `AgentGraph.NODE_TYPES` and in
   `TRANSFER_HANDOFF_DESTINATIONS`,
   then return its key from the route that decides it.
5. Transfer KPIs (`Transfer:Reason`, `Transfer:IsBusinessRule`,
   `Interaction:Outcome`) are selected once in
   `RouteTransferHandoffToTools.build_kpis` from `handoff_variant` (plus
   intent / auth / new-patient state). Do not add them on the inbound
   route that hops to the handoff node.

The transfer target (number, queue) comes from the clinic policy, not the
code, and a telephone number is never logged.

## Before you call it done

```bash
pytest tests/unit/test_transfer_handoff.py tests/unit/test_intent_businessrule.py -q
pytest tests/unit -q --tb=short
```

Test that the route returns the new key, that the node records the reason
with and without a model tool call, and that the spoken prompt contains the
variant's guidance.
