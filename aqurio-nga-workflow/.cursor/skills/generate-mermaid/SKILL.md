---
name: generate-mermaid
description: >-
  Refreshes the maintained Mermaid charts under docs/non-technical/mermaid.
  Use when the graph shape changes, a lane's routes change, or the user asks
  to refresh a Mermaid flowchart or the whole-call overview.
---

# Generate Mermaid charts

The steps live in `.cursor/commands/generate-mermaid.md`. Read that file and
follow it. `/generate-mermaid` runs the same file.

Pick the action from what was asked:

| Ask | Action |
|---|---|
| Every chart, or no lane named | no action: every lane, then the overview |
| One lane, or a stem | `subgraph` for that stem |
| Every lane and not the overview | `subgraph` |
| The whole-call chart only | `overview` |

## Before you call it done

The chart you wrote matches the path map in `agents/<agent>/graph_builder.py`.
Lane charts are `docs/non-technical/mermaid/<stem>.md`. The overview is
`docs/non-technical/mermaid/overview.md`.
