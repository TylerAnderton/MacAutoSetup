# How agent documentation is structured

Read this before editing docs in a LangGraph consumer. This workflow module
owns the **guide**. Each consumer owns **instance page bodies** (experience
text, walkthroughs, KPI status, ADR bodies, invariants statements, SDK and
overlay notes that are product-specific).

## Folder layout (`docs/technical/` and `docs/non-technical/`)

Consumers and this module keep two clear subfolders under `docs/`:

| Folder | Ownership | Examples |
|---|---|---|
| `docs/technical/` | Engineering / developer needs | Operator console, agent flow, design invariants, annex, best practices, code review, policy maintenance |
| `docs/non-technical/` | QA / PM / reporting / caller-facing explainers | Caller experience, flow walkthroughs, Lucid diagrams, Mermaid explainers for non-engineers, go-live checklist |

All process SoT pages and consumer instance pages live under these two
folders. At `docs/` root, only the index (`docs/README.md`) is allowed as a
process SoT page. Consumers may also keep ticket-scoped requirement packs under
`docs/requirements/<JIRA-KEY>/` (see annex **Requirements directory**). Shared
pages in this module:

- Technical: [operator-console.md](operator-console.md),
  [code-review.md](code-review.md),
  [policy-maintenance.md](policy-maintenance.md), plus this file,
  [design-rules.md](design-rules.md), [git-workflow.md](git-workflow.md),
  [deployment.md](deployment.md), [INVARIANTS.md](INVARIANTS.md), and
  [consumer-annex-schema.md](consumer-annex-schema.md)
- Non-technical: [go-live-checklist.md](../non-technical/go-live-checklist.md)

Expected agent package folders (annex path): `integrations/`, `nodes/`,
`reporting/`, `sub_agents/`, `utils/` (see `project.mdc` / annex schema).

## Two sides

Write each fact for the reader who needs it. Do not mix the two in one
checklist.

| Side | Question it answers | Reader | Typical consumer pages |
|---|---|---|---|
| Experience | What is supposed to happen for the caller | QA. They hear the call. They do not have the code. | `docs/non-technical/` caller experience |
| Engineering | How the pieces connect | An engineer, or an agent changing the graph | `docs/technical/` agent flow, plus the process docs in this module |

Experience text uses caller language: the exact line a caller should hear,
what a match means, and what happens on each branch. It does not name nodes,
routes, files, prompts, or state fields. Engineering text names those, and
it points at the experience page for what QA should hear.

The llmwiki submodule (path from the consumer annex) is a map. It links to
guides. It does not hold this guide.

## Required page types (consumer)

Every LangGraph consumer maintains:

| Page type | What it holds | Typical path |
|---|---|---|
| Invariants | Never-violate hard rules for this graph | `docs/technical/INVARIANTS.md` |
| ADRs | Lasting decisions for this graph | `docs/technical/adr/` |
| Caller experience | What QA should hear | `docs/non-technical/caller-experience.md` |
| Agent flow | Nodes, routes, generated diagrams for this graph | `docs/technical/agent-flow.md` |
| Flow walkthroughs | One layperson explainer per distinct caller path the agent owns (see below) | `docs/non-technical/` |
| Mermaid charts | Lane and overview charts for non-engineers | `docs/non-technical/mermaid/` |
| KPI status pages | What is published and deliberately omitted (as needed) | `docs/technical/kpis/` when present |
| Workflow annex | Filled values for the schema in `docs/technical/consumer-annex-schema.md` | `docs/technical/workflow-annex.md` |
| Requirements packs | Ticket-scoped requirements by Jira key | `docs/requirements/<JIRA-KEY>/` |
| Deployment inventory | Dialed TNs, LiveKit version, LM list IDs, Function App domains (annex heading) | recorded in the annex |
| SDK / pin notes | How this consumer uses the published `aqurio` wheel | `docs/technical/aqurio-sdk.md` |

Process docs shipped by this module (do not hollow-copy into the consumer):

| Page | What it holds |
|---|---|
| [documentation.md](documentation.md) | This file |
| [INVARIANTS.md](INVARIANTS.md) | Never-violate rules for **this** workflow module |
| [design-rules.md](design-rules.md) | Universal engineering rules; annex may specialize marked bullets |
| [git-workflow.md](git-workflow.md) | Branches, commits, MRs, pins, worktrees |
| [deployment.md](deployment.md) | Shared deploy/pipeline language |
| [consumer-annex-schema.md](consumer-annex-schema.md) | Required annex headings |

Overlay mechanics and product-specific SDK deep-dives stay in the consumer
(or its host docs). This module only requires that consumers document them
when they apply.

## Flow walkthroughs

Consumers keep walkthrough documents for the **distinct caller paths** the
agent supports (for example schedule, cancel, confirm, reschedule — or
whatever paths that product owns). Do not require fixed filenames: name and
place them so engineers and non-engineers can find the path they care about
(often under `docs/non-technical/`, for example `*-walkthrough.md`).

Each walkthrough:

- Explains the path in plain language for non-engineers.
- May include short “under the hood” notes that point at
  `docs/technical/agent-flow.md` and Mermaid/Lucid charts for maintained
  engineering detail.
- Is updated in the same change that alters that path’s caller-visible or
  routing behavior.

When a path is added, add a walkthrough. When a path is removed, remove or
clearly retire its walkthrough.

## What a section contains

`docs/non-technical/caller-experience.md` is the what. Each heading is
something QA can hear on a call. A checklist there is a caller outcome, not a
code check.

`docs/technical/agent-flow.md` is the how. Each phase has three parts, in this
order:

1. **Purpose.** One or two sentences so the wiring has a subject.
2. **Technical structure.** Each node, the route or fixed edge that leaves
   it, and the state it writes. Names match the graph builder declared in
   the consumer annex.
3. **Flowchart.** A pointer to the Mermaid chart for that lane.

Other pages use stable `##` headings so a host can override a single section
when it deliberately differs.

## Docs generation at repin and promote

When a consumer **repins** this module, **promotes** a branch, or runs another
step that requires documentation updates:

1. Check the consumer against this module's documentation and project-structure
   requirements (this page, the annex schema, design-rules, invariants).
2. Generate or refresh required consumer docs the change or pin implies
   (Mermaid via `generate-mermaid` when graph/flow docs are in scope; annex
   headings; instance pages listed as required above).
3. Refuse to treat the step as done while required docs are missing or stale.

Confluence sync remains mandatory on promote (`promote-a-branch`); it is not
newly mandatory on every feature MR.

## Honesty

Do not claim a path that does not exist in the consumer. Read the annex.
When Mermaid or Lucid charts are required by a skill, refresh them in the
same change that alters graph shape.
