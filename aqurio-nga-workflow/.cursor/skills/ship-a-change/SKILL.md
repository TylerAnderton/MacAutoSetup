---
name: ship-a-change
description: >-
  Takes a agent change from a working tree to QA and production — the checks,
  the commit, the merge request, the docs that must move with it, Confluence
  sync, and the deploy jobs. Use when a change is ready to commit, opening or
  updating an MR, or deploying to QA or PROD.
---

# Shipping a change

Nothing is committed or pushed until the user asks.

## 1. Prove it

- Tests for the behavior exist and pass (`.cursor/rules/tests.mdc`).
- Rebase onto the MR target parent, then `pytest tests/unit`, `compileall`,
  and `pyright` green — every time before opening or updating the MR
  (`docs/technical/git-workflow.md`, `understand-the-tests`).
- `git status` shows no `.env`, `.env_*`, `local.settings.json`, tokens, or
  wheels.

## 2. Move what describes it

| If the change… | Also update |
|---|---|
| changes what the caller should hear or experience | `docs/non-technical/caller-experience.md` (host overlays: only the delta headings that differ) |
| changes wiring, phases, routes, or how a call moves | `docs/technical/agent-flow.md` and Mermaid via `generate-mermaid` / `.cursor/commands/generate-mermaid.md` |
| alters graph shape or a sub-agent's paths only | Mermaid charts (`generate-mermaid`): `subgraph` for touched lanes, `overview` when a node is added or removed |
| makes an architectural decision | a new ADR with `/adr` (`.cursor/commands/adr.md`) |
| touches a hard rule | `docs/technical/INVARIANTS.md` (never weaken one for convenience) |
| changes topology, envs, or the worker contract | `docs/llmwiki` via the `llmwiki` skill |
| adds a skill or rule | the tables in `AGENTS.md` and `docs/README.md` |
| is a customer-host deviation (override or policy switch) | that host's `docs/` delta headings per `docs/technical/documentation.md` |
| touches deploy or policy upload path | `docs/technical/deployment.md` |

How to write those pages: `docs/technical/documentation.md`. Generate or
refresh required docs in the **same** change so they meet this module's
documentation and structure standards; refuse to treat the ship step as done
while those docs are missing or stale. Doc updates ship in the same review
diff as the code. Keep guide pages current even when Mermaid already moved.
Refresh Mermaid whenever graph structure or flow changed — part of ordinary
docs work, not optional.

## 3. Sync Confluence

Confluence sync is **required** when promoting onto `staging` or `main` — that
gate lives in `promote-a-branch`. During ordinary feature work, sync is
**not** required on every MR; run `sync-docs-to-confluence` when the user asks
**or** whenever a sync is appropriate (Atlassian MCP only; Mermaid via
Confluence macros). Folder IDs come from the consumer annex, not from
hard-coded URLs in the skill.

Optional a-stack **`/review`** may help before opening an MR or on an existing
MR — run it **only** when the user explicitly requests `/review` (or
equivalent). See `docs/technical/code-review.md`. Prefer GitLab MCP for MRs
and pipelines; `glab` is allowed when matching a-stack patterns.

## 4. Commit and MR

Conventional Commits per `.cursor/rules/commits.mdc`. **Branch names, MR
target, title shape, and description checklist** are defined only in
`docs/technical/git-workflow.md` — follow that page; do not invent a shorter MR
template here. Feature MRs target `develop`. Keep the MR description current
if the change moves. Promotion onto `staging` / `main` uses
`promote-a-branch`.

**Human merges only.** After green CI, tell the user the MR is ready. Never
call GitLab merge / `accept_merge_request`, never arm auto-merge or
merge-when-pipeline-succeeds, and never start merge trains.

Branch deploy roles (jobs named in the annex when they differ):

| Branch | Role |
|---|---|
| `develop` | feature MR target; local integration of parallel worktrees; optional manual deploy → dev |
| `staging` | promote / QA line; manual deploy job → QA |
| `main` | production line; manual deploy job → PROD |


## 5. Deploy

Policy List Management / LiveKit attach: `docs/technical/deployment.md`.

`deploy:develop` / `deploy:staging` / `deploy:main-blue` / `deploy:main-green` are manual jobs after `test:pytest` and
`test:lint`. Those jobs come from the shared graph-deploy pipeline pinned by
`.gitlab-ci.yml`. Secret app settings are Key Vault references written by
the settings script in the deploy image. Public settings are job variables
in that shared pipeline.
`ENVIRONMENT_OVERRIDES` in `.gitlab-ci.yml` groups `shared`, `develop`,
`staging`, and `main`. Each entry has `key`, `value`, and `source`. `manual`
stores the value as written. `kv` uses the value as a Key Vault secret name.
`shared` applies on those three branches. A branch group overlays it. After deploying, check `GET /api/health` on the Function.
