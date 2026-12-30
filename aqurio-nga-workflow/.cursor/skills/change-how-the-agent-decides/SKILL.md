---
name: change-how-the-agent-decides
description: >-
  Changes where a call goes next — route handlers, conditional edges,
  resume after the caller speaks, and retry limits. Use when changing routing,
  adding a branch or a node, changing when a step repeats, or when a call loops
  or restarts unexpectedly.
---

# Changing how the agent decides

Every decision is a `RouteHandler` in `agents/<agent>/sub_agents/<area>.py`
whose `call` returns a **string key**. `AgentGraph` in
`agents/<agent>/graph_builder.py` maps each key to a
node in `add_conditional_edges(source, route, {key: node, "end": END})`.

## The rules that fail silently

- **The key, not the node.** A router returns a key from the path map. A key
  missing from the map raises at runtime; ending the turn is the string
  `"end"`, never `END` itself.
- **Node name is not handler name.** `graph.add_node("detect_intent",
  hmihy_tools)` runs `HmihyTools`, whose `name` is `hmihy_tools`. The graph
  key routes; the handler `name` is what spans and the KPI catalog use.
- **Every utterance re-enters at START.** `BaseGraph.route_entry` runs first.
  When `blank_utterance_count` is at or over `Settings.no_utterance.threshold`
  (default 3, `route_to` `transfer_agent`), that turn opens `route_to`.
  Otherwise `AgentGraph.route_resume` decides where the caller lands. Override
  `route_resume`, not `route_entry`, so the blank check stays. A speaking
  node that can end a turn must be in `RESUME_AGENTS` and `ENTRY_DESTINATIONS`
  (`_RESUME_AGENTS` / `_ENTRY_DESTINATIONS` on `graph.py`), or the caller is
  greeted again.
- **A branch on a key nothing writes always falls through.** When the
  fall-through is the node you came from, that is a livelock that loops to the
  recursion limit. Confirm a tool or handler writes what the router reads.
- **Every outcome of a backend call needs a failure branch** — normally
  `transfer_handoff_agent_api_submit_failure` or
  `transfer_handoff_agent_api_no_availability` via
  `TRANSFER_HANDOFF_DESTINATIONS` (`_TRANSFER_HANDOFF_DESTINATIONS`).
- **Transfer detection comes first.** Tool routes check
  `has_detect_transfer(state)` before anything else; keep that order in a new
  route.

## Bounding a loop

Three mechanisms exist — reuse them:

- A dedicated retry node (`auth_by_dob` → `auth_by_dob_retry`) with a flag in
  its state group (`auth_dob_second_attempt_done`) that the next route reads.
- `threshold_count` per node in `Settings.agent_settings`
  (`agents/<agent>/utils/settings.py`), enforced by `StateHelper.threshold_exceeded`
  in `route_resume`, which hands the caller to a person.
- `Settings.no_utterance` on `BaseSettings` (inherited by the agent `Settings`):
  consecutive `...` blanks. Default is threshold `3`, route `transfer_agent`.
  `0` turns the check off. The count is `blank_utterance_count`, written at
  turn ingest, not inside the router.

A count kept inside a router does not survive: a conditional edge returns only
a label. The tally is written by a node.

## Decision models

When the decision is a typed classifier over text or messages (probabilities,
not a chat reply), use an SDK decision model / `TypeSafeCall` per
`docs/technical/design-rules.md` and Confluence
[Support for Decision Model](https://advantone.atlassian.net/wiki/spaces/AET/pages/4951441451/Support+for+Decision+Model).

For classifiers over **user speech**:

- Always include an **`unanswered`** label.
- Do not add helper gates that skip calling the decision model.
- When the label is `unanswered`, route back to the speaking node to re-prompt.

## Steps

1. Change or add the `RouteHandler` next to the sub-agent it serves; keep it
   sync (it reads state and waits for nothing).
2. Add every new key to the path map on `AgentGraph`, and any new speaking
   node to `RESUME_AGENTS` / `ENTRY_DESTINATIONS`.
3. A new route or destination that reports KPIs needs catalog entries —
   see `change-the-kpis`.
4. Regenerate that lane's Mermaid chart with the `subgraph` action in
   `.cursor/commands/generate-mermaid.md`. When a node is added or removed,
   also run the `overview` action. Prefer Mermaid / Lucid for diagrams.

## Before you call it done

```bash
pytest tests/unit/test_graph_compile.py tests/unit/test_route_entry.py tests/unit/test_kpi_state_paths.py -q
pytest tests/unit -q --tb=short
```

Add a test that drives the router with `make_state` from `tests/support.py`
and asserts the key for the new branch **and** for the case that must not take
it.
