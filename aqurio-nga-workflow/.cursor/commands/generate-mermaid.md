# Generate Mermaid

Refresh the maintained charts under `docs/non-technical/mermaid/`. One slash command. The
first word after the command name is the action. A stem after `subgraph`
limits that action to one lane.

| You type | Action |
|---|---|
| `/generate-mermaid` | Every lane, then the overview. |
| `/generate-mermaid subgraph` | Every lane. |
| `/generate-mermaid subgraph <stem>` | One lane. |
| `/generate-mermaid overview` | The whole-call chart only. |

An unknown action gets the same list, then a stop. Do not guess an action.

These charts are the picture a graph change maintains.

## subgraph

One source file becomes one chart:

| Source | Output |
|---|---|
| `agents/<agent>/sub_agents/<name>.py` | `docs/non-technical/mermaid/<name>.md` |
| `agents/<agent>/nodes/<name>.py` | `docs/non-technical/mermaid/<name>.md` |

Create `docs/non-technical/mermaid/` if it is missing. Overwrite the chart when it already
exists.

A named stem limits the write to that file. When no stem is named, discover
the set from the tree: every `agents/<agent>/sub_agents/<stem>.py` except
`__init__.py`, and every `agents/<agent>/nodes/<stem>.py` except `__init__.py`.

Each file is a short title and one fenced mermaid flowchart. Node ids are
the graph node names `AgentGraph` wires in `agents/<agent>/graph_builder.py`. Edge
labels are the route keys in that path map, including `end`. A fixed edge
has no label. Do not invent a destination that the path map does not
contain.

Read the module and the matching method on `AgentGraph` before writing. Code
wins over an older chart.

## overview

Read `agents/<agent>/graph_builder.py`. Open `agents/<agent>/graph.py` only to
confirm it compiles the same `AgentGraph`. Overwrite `docs/non-technical/mermaid/overview.md`
with one mermaid flowchart of the broad call.

Each node is one source file: a module under `agents/<agent>/sub_agents/` or
`agents/<agent>/nodes/`. Do not draw the tool nodes, routers, or retry steps
that live inside that file. An edge means that file can hand the call to
another file. Label the edge with a short reason for the handoff, not the
route key. Lane detail stays in `docs/non-technical/mermaid/<stem>.md`. The overview
shows how those lanes connect.
