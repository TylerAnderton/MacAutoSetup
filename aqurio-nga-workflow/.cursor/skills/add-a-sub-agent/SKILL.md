---
name: add-a-sub-agent
description: >-
  Adds a whole new capability to the agent — a new caller intent or flow
  with its own speaking node, tools, routes, state, prompt, and fixtures, wired
  into the graph end to end. Use when the agent must handle something it does
  not do today, or when splitting an existing sub-agent into its own step.
---

# Adding a sub-agent

A sub-agent is a module in `agents/<agent>/sub_agents/<area>.py` holding the
handlers for one step of the call. `cancel.py` is the smallest,
`insurance.py` a complete speaking one. This skill is the order of work; the
detail of each piece is in the skill named beside it.

## 1. Decide how callers reach it

- **A new intent** (the caller asks for it): add it to `IntentLiteral` and the
  `DetectIntentArgs` description in
  `agents/<agent>/sub_agents/tools/detect_intent.py`, then route it from
  `HmihyRoute` (before auth) or the controller routes in `controller.py`
  (after auth). Whether a clinic offers it is policy: `Helper.is_intent_enabled`
  reads the policy's `allowed` block, so an intent a clinic has off goes to
  `transfer_handoff_agent_policy_intent_disabled`.
- **A step inside an existing flow**: route to it from the route that
  precedes it (`change-how-the-agent-decides`).

## 2. Write the module

| Piece | Base | Skill |
|---|---|---|
| The speaking node | `AgentHandler`, `async def call`, model from `Settings.openai_call` | `change-what-the-agent-says` |
| Its prompt | `…Prompt(AgentPrompt)` in `sub_agents/prompts/<area>.py`, English and Spanish; no negative prompting (`.cursor/rules/prompting.mdc`, `docs/technical/design-rules.md`) | `change-what-the-agent-says` |
| What it captures | a tool + `ToolHandler` writing a state group | `add-a-tool` |
| What it submits | a `ToolHandler` awaiting `AsyncEHRService(state)` | `add-a-backend-call` |
| Where it goes next | one `RouteHandler` per decision, sync | `change-how-the-agent-decides` |

Give every handler the same `role` (the area) and a unique `name`. Bind
`detect_transfer` on the speaking node and check `has_detect_transfer(state)`
first in its tool route.

## 3. State and settings

- A new group: a `TypedDict` in `agents/<agent>/state/state_v1.py` and `agents/<agent>/state/state_v2.py` **and** a field on
  `AgentState` with `merge_group(...)`, or its writes are dropped.
- An entry in `Settings.agent_settings` (`agents/<agent>/utils/settings.py`) for
  the node: `LLMSetting`, `threshold_count`, and any canned lines.

## 4. Wire it into the graph

`AgentGraph` subclasses `BaseGraph`. If `NODE_TYPES` has no `transfer_agent`
or `end_call`, the SDK fallback of that name is registered. A fallback
whose name is already a state channel is skipped (`end_call` is an agent
state group, so this agent keeps `end_call_agent` and does not gain an `end_call`
node).

In `AgentGraph` (`agents/<agent>/graph_builder.py`): add the handler to `NODE_TYPES`
and `add_conditional_edges` from the node through its route in the matching
`add_*` method (or `add_extra` for a clinic overlay), with every key it
returns, `"end": END` included. Then:

- the speaking node in `RESUME_AGENTS` and `ENTRY_DESTINATIONS` (`_RESUME_AGENTS`
  / `_ENTRY_DESTINATIONS` on `agents/<agent>/graph.py`), so the
  caller's next sentence comes back to it;
- a failure branch for every backend outcome and a transfer branch
  (`TRANSFER_HANDOFF_DESTINATIONS` / `_TRANSFER_HANDOFF_DESTINATIONS`);
- KPIs for each new hop (`change-the-kpis`).

## 5. Prove it

```bash
pytest tests/unit/test_graph_compile.py tests/unit/test_route_entry.py tests/unit/test_kpi_state_paths.py -q
pytest tests/unit -q --tb=short
pyright
python app.py tests/<fixtures>/<clinic>/input.json --trace
# or: python app.py tests/<fixtures>/<clinic>/<flow>/001.json --trace
```

- A `tests/unit/test_<area>.py` with each handler driven as in
  `understand-the-tests`: the happy path, the caller who will not answer, the
  backend failure, and the transfer request.
- A fixture under `tests/<fixtures>/<clinic>/` (site-root `input.json` and/or
  `<flow>/` task folders — not an `input/` subdirectory) that walks the call
  through the new step with `MODE=DEV`.
- Regenerate the Mermaid charts from `.cursor/commands/generate-mermaid.md`:
  `subgraph` for the module, `overview` for the new lane.
