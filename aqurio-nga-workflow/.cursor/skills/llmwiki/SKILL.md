---
name: llmwiki
description: >-
  Read the consumer agent guide and keep the NGA llmwiki submodule current.
  Use when changing the agent graph, a host overlay, or these docs, and
  when a change touches cross-project topology, environments, the worker
  contract, or sibling NGA projects.
---

# llmwiki

Use when the user asks to update the cross-project wiki, when implementing a
change that may affect the NGA map, or when answering cross-project / env
topology questions that need a fresher pin.

Canonical submodule path: **`docs/llmwiki`**  
Remote: `https://gitlab.com/intelepeer.ai/aqurio/next-gen-agent/aqurio-nga-llmwiki.git`

**Canon lives in the wiki** (available after submodule init). Prefer those
pages over duplicating policy here:

| Topic | Wiki page |
|---|---|
| Read order / ownership | `docs/llmwiki/README.md` |
| Vend submodule + pin | `docs/llmwiki/CONSUMER.md` |
| Where ADRs / contracts / runbooks live | `docs/llmwiki/DOCUMENTATION.md` |
| When to update + write workflow | `docs/llmwiki/CONTRIBUTING.md` |
| PHI / secrets ban | `docs/llmwiki/SECURITY.md` |

## This-repo checklist (bump pin)

1. Confirm the change class requires a wiki update (see wiki CONTRIBUTING).
2. Edit on a short-lived branch from wiki **`main`** (separate checkout or
   this submodule with a branch checked out).
3. Open an MR into wiki `main`. Do not auto-merge.
4. After merge, bump the pin in **this** repo:

```bash
cd docs/llmwiki && git fetch origin && git checkout <merged-main-sha> && cd ../..
git add docs/llmwiki
```

5. Point `AGENTS.md` / `docs/README.md` at new wiki entrypoints if any.
   Mention the paired wiki MR in the project MR description.

## Agent guide

Before changing the graph, a host overlay, or these docs, read:

| Page | Path |
|---|---|
| How docs are structured | `workflow/docs/technical/documentation.md` (or this module’s copy) |
| What the caller experiences | consumer `docs/non-technical/caller-experience.md` |
| How the call is wired | consumer `docs/technical/agent-flow.md` |
| Design rules | `workflow/docs/technical/design-rules.md` |
| Overlay / host deltas | consumer annex overlay docs path |
| SDK / pin notes | consumer annex SDK notes path |
| Git, pins, worktrees | `workflow/docs/technical/git-workflow.md` |

On a host that vendors a shared agent project as a submodule, prefix
consumer instance paths with that submodule directory (name from the annex).
A heading in the host’s `docs/` replaces the shared heading of the same name.
The wiki maps this layout; guide text stays in the workflow module or the
shared agent docs, not as hollow host copies.

## Answering humans

Read `docs/llmwiki/README.md`, `docs/llmwiki/projects/`, and
`docs/llmwiki/deployments/` first. Prefer
wiki links plus project canonical docs over inventing topology. Do not
`git pull` inside the submodule to floating `main` for reproducible answers
unless deliberately bumping the pin.
