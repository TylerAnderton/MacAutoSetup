# Consumer annex schema

Every LangGraph consumer that vendors this workflow module maintains a
Markdown annex (recommended path: `docs/technical/workflow-annex.md`) with **at least**
the headings below. Skills and rules read this file instead of hard-coding
project paths or Confluence IDs.

Fill values under each heading. Keep secrets out of the annex.

## Agent package path

Absolute-from-repo-root path to the agent package (example shape:
`agents/<agent>/`).

## Graph builder module path

Module path that defines the graph builder class (example shape:
`agents/<agent>/graph_builder.py`).

## Fixture roots

CLI / evaluation fixture roots (example shape: `tests/<fixtures>/`).

## Requirements / pin file

File that pins the published `aqurio` wheel (often `requirements.txt`).

## Requirements directory

Path where the consumer keeps ticket-scoped requirements (recommended:
`docs/requirements/<JIRA-KEY>/`). One directory per Jira key for the
requirement packs that drive implementation. This module does not ship those
packs.

## Deployment inventory

Document for each deployment line (or TN group) the consumer uses:

- dialed telephone numbers;
- which LiveKit version those numbers route to;
- List Management list IDs used for policies;
- Function App **domains** the Operator Console Graph Agent settings point at
  (not Function App version strings).

## SDK / pin notes path

Consumer-owned page that documents how this project uses the published
`aqurio` wheel and related pin/prove commands (often `docs/technical/aqurio-sdk.md`).
The workflow module does not ship that body.

## Overlay docs path

Optional. Path to consumer-owned overlay / host-delta documentation when
this project is extended by customer hosts. Omit when not applicable.

## Walkthrough docs

List or glob of walkthrough documents for distinct caller paths (no fixed
filenames required). See `docs/technical/documentation.md`.

## llmwiki path

Path to the llmwiki git submodule if present (often `docs/llmwiki/`).

## Commit scopes

Extra Conventional Commit scopes beyond the portable set in
`docs/technical/git-workflow.md` (agent package scope name, site/customer scopes, …).

## Deploy job names

CI job names for QA and PROD deploys, plus any required health-check URLs
or commands (no secrets).

## Confluence — shared docs folder

Space/folder URL or ID for centralized/shared agent docs sync.

## Confluence — overlay docs folder

Space/folder URL or ID for customer overlay docs sync.

## Confluence — customer example folder

Optional. Example customer tree folder for sync skill demos.

## GitLab project refs

GitLab project path(s) for this consumer and, when relevant, its customer
hosts.

## Host submodule name

For customer hosts: directory name of the centralized submodule (usually
`centralized`). Centralized consumers leave this as n/a and use `workflow/`
directly.
