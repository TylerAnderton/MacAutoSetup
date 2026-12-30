# Git workflow

Portable branching, commits, and merge-request rules for this workflow module
and for LangGraph consumers that vendor it. Deployed branches are typically
`staging` (QA) and `main` (production). `develop` is where parallel worktrees
are combined and tested locally; it is not a deploy branch. Confirm any
deviation in the consumer annex.

## Branches

Cut the feature branch from `develop`, or from a parent feature branch.
Never from `main`.

| Situation | Name |
|---|---|
| A Jira key exists | `feature/CI-1234-CamelCaseBrief` |
| No Jira key | `feature/<kebab-brief>` |

`CI-1234` is the Jira key. With a ticket, `CamelCaseBrief` is a shortened
title with no spaces. Without a ticket, the brief after the slash is
kebab-case (for example `feature/nga-workflow-updates-01`).

Rebase onto that parent before starting work, and again just before the MR.

| Repo | Feature MR target |
|---|---|
| This workflow module | `develop` |
| A LangGraph consumer | `develop` |

Merge feature branches into a local `develop` when several worktrees need to
be tested together. That local merge is not a substitute for the MR.

## Commits

Conventional Commits, English, imperative. The subject is at most 72
characters and says why. One logical change per commit.

```
<type>(<scope>): <summary>
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`, `build`,
`perf`.

Scopes, omitted when the change is repo-wide — see `.cursor/rules/commits.mdc`
and the consumer annex for extras.

When a Jira key exists, put it in the footer:

```
CI-1234
```

The key stays on the branch name, the commit footer, and the merge request.
Code and tests do not name the ticket. No ticket key in a file name, a test
or fixture name, a class or function name, or a comment that exists only to
cite the ticket. Name the behavior.

A submodule pin change is its own commit, not part of the feature commit:

```
chore(deps): bump workflow submodule
```

Do not commit `.env`, `.env_*`, tokens, `local.settings.json`, or wheels.
Create a commit only when the engineer asks for one.

## Checks before the MR

Rebase onto the MR target parent every time before opening or updating the
MR. From the repo root, run the tests for the change, then the project's
full unit suite and typecheck (for this module: `pytest` and `pyright` as
configured in `pyproject.toml`). For a consumer, follow that project's
`pyproject.toml` / CI commands (often `pytest tests/unit`, `compileall` on
the host and agent packages, and `pyright`).

Lint and tests are green before the MR is opened. Code review happens before
merge; do not merge an unrebased branch with a red suite.

## Merge request conventions

**Title.** Conventional Commits style subject. When Jira keys exist, append
them at the end of the title, space-separated:

```
docs(skills): refresh workflow guidance CI-1234 CI-5678
```

**Description.** Write enough that a reviewer who was not in the planning
chat can approve or reject without guessing. At minimum include:

1. **Summary** — what changed and why (caller impact and/or engineer impact).
2. **Scope** — paths or subsystems touched; explicitly call out anything
   deliberately left unchanged.
3. **Behavior** — describe the caller and/or engineer experience this MR
   delivers. Reference related tickets when available. Do **not** use
   before/after comparison wording. Name new skills, rules, commands, annex
   headings, or public docs when they are part of the change.
4. **Verification** — exact commands run (pytest, pyright, manual smoke) and
   their results; fixture or sample inputs when relevant.
5. **Tickets** — every related Jira key as a markdown hyperlink to
   `https://advantone.atlassian.net/browse/<KEY>`, with one line each on what
   this MR does for that ticket. List GitLab issues similarly when relevant.
6. **Risks and follow-ups** — migration notes, pin/repin steps consumers must
   take, known gaps, and any follow-up MR already planned.
7. **Docs** — which process or instance docs moved with the change (or why
   none were required).

Thin descriptions that only restate the title are not acceptable. Skills that
open or update MRs (`ship-a-change`, `promote-a-branch`, and peers) cite this
template — do not invent a shorter checklist in a skill body.

**Human merges only.** Agents open or update MRs and report when CI is green;
they never call GitLab merge / `accept_merge_request`, never arm auto-merge or
merge-when-pipeline-succeeds, and never start merge trains. Tell the user the
MR is ready and leave merging to a human.

Optional a-stack **`/review`** may help before opening a **feature** MR. Run
it on feature work **only** when the user explicitly asks. **Promotion** MRs
always run `/review` first (`promote-a-branch`). See
[code-review.md](code-review.md).

Deploy and policy upload steps for agent consumers:
[deployment.md](deployment.md).

## Branch promotion (`staging` / `main`)

Promoting integrated work onto a deploy line is a deliberate operator action.
Use the **`promote-a-branch`** skill when the user asks to promote.

| Promotion | Typical source | Target |
|---|---|---|
| QA line | `develop` | `staging` |
| Production line | `staging` | `main` |

### Unify histories, then promote

Source and target must share a unified history **before** any promotion
branch exists. That keeps deploy lines from drifting and keeps hotfixes that
landed only on the target from being dropped when source is promoted.

1. **Identify** source and target (table above; confirm annex names).
2. **Intermediary rebase branch** — cut from **source**
   (`chore/rebase-<source>-onto-<target>`). Rebase that branch onto
   **target**. Do not rebase the protected source tip in place.
3. **Land or skip the intermediary:**
   - If the rebased tip **differs** from source (target-only commits now under
     the replayed source history, conflict resolutions, or any commit/tree
     change that would alter source), **force-push** the intermediary tip
     directly onto **source** after the user explicitly confirms the
     force-push. Source must be `develop` or `staging`. Do **not** open an
     intermediary MR. Never force-push `main` or a feature branch.
   - If there are **no diffs** (source already contains target's history;
     rebase was a no-op), **skip** the intermediary — delete it and do not
     force-push.
4. **Promotion branch** — only after the unify step, cut
   `chore/promote-<source>-to-<target>` from the **current** source tip.
   Open the promotion MR **promotion branch → target**. Do not reuse the
   intermediary rebase branch as the promotion branch. A human merges that MR.

### Gates before the promotion MR is ready

1. **Docs gate** — documentation that should have moved with the commits being
   promoted is present and current, and meets this module's documentation and
   structure standards. Generate or refresh required consumer docs the pin or
   promotion implies (including Mermaid via `generate-mermaid` when graph or
   flow docs are in scope). Refuse to treat the promote as done while required
   docs are missing or stale.
2. **Confluence sync** — run `sync-docs-to-confluence` for those docs and wait
   until it completes. Confluence sync is **required** at promotion; during
   ordinary feature development it is optional (user request or when the agent
   deems a sync appropriate).
3. **`/review`** — always run a-stack `/review` before opening or updating the
   promotion MR.
4. **Release ticket** — for `staging` → `main`, run `release-ticket` and save
   the draft where the user chooses.
5. **MR description** — use the template above; state that histories were
   unified (intermediary force-pushed onto source or skipped with rationale).

Prefer GitLab MCP for MRs and pipelines; `glab` is allowed when it matches
a-stack patterns. Do not invent raw curl-to-GitLab as the preferred path.
After green CI and completed gates, tell the user the MR is ready — do not
merge it.

## Submodule pins (`workflow/`)

LangGraph consumers vendor this module at `workflow/`. The pin is always a
commit SHA. Default move target is workflow `origin/main`. `repin-workflow`
and `/workflow-sync` move the pin and re-run `scripts/link-cursor-assets.sh`.
Do not point `.gitmodules` at a floating branch. See root `CONSUMER.md`.

- After a rebase, checkout, or pull that records a submodule SHA, run
  `git submodule update --init --recursive` so the checkout matches the pin.
- Moving the pin is intentional; `submodule update` alone does not change
  which SHA the superproject records.

## Worktrees

On Git 2.55 a fresh linked worktree gets its own submodule checkout.
`git worktree add` leaves each submodule directory empty. Initialize every
vendored submodule **inside that worktree** so its gitfile points at the
worktree's own module directory under
`.git/worktrees/<that-worktree>/modules/…`, not at the primary checkout's
shared `.git/modules/…` entry.

Use the submodule path(s) this repo actually vendors (this module often has
none; a LangGraph consumer typically has `workflow/` and may have
`docs/llmwiki/`; host overlays name theirs in the annex). Below,
`<submodule>` means one of those paths.

Create a worktree like this:

1. From the primary checkout, add the worktree on the feature branch. Leave
   the primary checkout on its current branch.
2. In the new worktree, for each vendored submodule run
   `git submodule update --init --checkout <submodule>`.
3. Confirm `<submodule>/.git` points at
   `.git/worktrees/<that-worktree>/modules/<submodule>`.
4. Confirm the primary checkout's `core.worktree` in
   `.git/modules/<submodule>/config` still points at the primary's
   `<submodule>` directory (not the new worktree).
5. Hand that directory to lazygit (or the editor) as the working tree.

If `<submodule>/.git` already points at the shared module — including a
linked path under `.git/modules/<submodule>/worktrees/` — fix the gitfile so
it points at this worktree's own module directory **before** any update. Do
not start an update from the shared-module state; that rewrites the primary
checkout's `core.worktree`.

After that, the ordinary commands are correct. Submodule update syncs that
worktree's checkout to the pin. A pin bump is a separate commit: check out
the new SHA in that worktree's clone, then commit the gitlink in the
superproject. `git worktree remove` deletes that worktree's module
directory. The primary submodule stays where it is.

A worktree may symlink `.venv` to the primary checkout's virtualenv, create
its own virtualenv, or call an interpreter by absolute path.

Repeat the same init/confirm steps for every additional submodule the
worktree needs (for example `docs/llmwiki` beside `workflow/`).
