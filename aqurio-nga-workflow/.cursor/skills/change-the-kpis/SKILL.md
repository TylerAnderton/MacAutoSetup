---
name: change-the-kpis
description: >-
  Adds or changes the KPIs the agent graph reports on each routed hop — catalog
  entries, selection in a route's build_kpis, and values read from state or
  tool calls. Use when a report is missing a KPI, a new route or destination
  needs reporting, or a KPI value is wrong or empty.
---

# Changing the KPIs

A KPI is published when a `RouteHandler` picks a destination. Two pieces:

| Piece | Where |
|---|---|
| **Definitions** — `role → route_name → dest → [kpi]` | `KpiCatalog.DATA` in `agents/<agent>/reporting/kpi_catalog.py` |
| **Selection** for this hop | the route's `build_kpis(name, dest, state)`, choosing with `self.pick_kpis(catalog, (kpi_name, default), …)` |

The SDK adds the global `Process:Type` KPI to every hop and posts in the
background (`publish_kpi` does not wait for the KPI service), so a slow KPI
service cannot hold a call.

## The silent failures

- **`pick_kpis` matches `(kpi_name, default)` exactly.** A spec whose default
  is not in the catalog for that `role / route_name / dest` is dropped without
  a word. Add the catalog entry first.
- **`role` and `route_name` are the handler's `role` and `name`**, not the
  graph node key. A catalog block under the node name is never read.
- **Aliased destinations.** A route may look up a different `dest` than it
  returns (`CancelRoute` reads `closing` when it goes to `hemihy`); keep the
  alias and the catalog in step.
- **Value sources.** `static` uses `default`; `state` reads a dotted path in
  `data` (`intake.insurance_name`); `tools` reads a tool-call argument. A
  `state` path nothing writes reports the default forever.

## Steps

1. Add or edit the entry in `KpiCatalog.DATA` under the handler's `role` and
   `name` and the destination key.
2. Select it in `build_kpis` for that destination. Return `[]` for `"end"`.
   Transfer KPIs (`Transfer:*`, `Attempted & Transferred`) are selected
   only in `route_transfer_handoff_to_tools` (`agents/<agent>/sub_agents/transfer.py`).
   Inbound hops to a `transfer_handoff_agent*` node must not publish them.
3. A new `state` path must be a real field of a state group.

## PHI

KPIs are a data contract with the KPI service. Some already carry
caller-provided values (`Authentication:DOB:ProvidedValue`); do not add a new
PHI-bearing KPI without that being agreed, and never log KPI payloads.

## Before you call it done

```bash
pytest tests/unit/test_kpi_state_paths.py -q
pytest tests/unit -q --tb=short
```

`KpiCatalog.validate(build_graph(checkpointer=None))` must return no problems,
and `test_every_catalog_state_path_resolves` covers new `state` paths. Add a
test asserting the exact KPI names `build_kpis` returns for the new
destination.
