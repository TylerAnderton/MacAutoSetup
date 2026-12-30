---
name: promote-a-branch
description: >-
  Promotes integrated work from develop to staging or from staging to main with
  docs gates, Confluence sync, mandatory /review, and GitLab merge requests.
  Use when the user explicitly asks to promote a branch line, open a promotion
  MR, or move commits onto staging or main.
---

# Promote a branch

Promotion is **never automatic**. Do not run this skill on merge hooks, CI
schedules, or because a feature MR merged into `develop`. Run it only when the
user explicitly asks to promote.

## Lines

| Promotion | Typical source | Target | Deploy line |
|---|---|---|---|
| QA | `develop` | `staging` | manual deploy → QA |
| Production | `staging` | `main` | manual deploy → PROD |

Confirm branch names in the consumer annex when they differ from
`develop` / `staging` / `main`.

Canonical promotion rules and MR wording live in
[`docs/technical/git-workflow.md`](../../../docs/technical/git-workflow.md) (branch promotion
section). **MR titles and descriptions** must follow the **Merge request
conventions** checklist on that page — do not invent a shorter template.

## Preconditions (hard gate)

1. **Tests and typecheck** on the commits being promoted are green on the
   source branch (same bar as a feature MR in `ship-a-change`).
2. **Docs that must move with those commits** are present and current in the
   promotion set, and meet this module's documentation and structure standards
   (`docs/technical/documentation.md`, annex schema, design-rules, invariants).
   Generate or refresh required consumer docs the promotion implies (instance
   docs, `docs/technical/agent-flow.md`, ADRs, annex deltas, and similar). If
   graph structure or caller flow changed, **Mermaid** under
   `docs/non-technical/mermaid/` must be refreshed (`generate-mermaid`) and
   included in the promotion set.
3. If any required doc is missing, stale, or only on a feature branch,
   **stop and refuse** — name what is missing. Do not open or update a
   promotion MR with a failed docs gate.

During feature work, engineers may run `sync-docs-to-confluence` when they ask
or when another skill deems it appropriate. **Confluence sync is mandatory
before a promotion MR is ready** (see below).

## Steps

1. **Identify the promotion** — QA (`develop` → `staging`) or PROD
   (`staging` → `main`). Confirm with the user when ambiguous. Call the
   upstream line **source** and the deploy line **target**.
2. **Unify histories before any promotion branch** — do this **before** cutting
   a promotion branch. Divergent source/target histories cause missed fixes
   and painful promotion MRs; the unify step is mandatory even when the lines
   look close.

   1. Fetch both tips. Record `SOURCE` and `TARGET` SHAs.
   2. Cut an **intermediary rebase branch** from **source** (name pattern
      `chore/rebase-<source>-onto-<target>`, for example
      `chore/rebase-develop-onto-staging`). Do not rebase the protected
      source branch tip in place.
   3. On that intermediary, **rebase onto target**
      (`git rebase origin/<target>`). Resolve conflicts on the intermediary
      only; keep the intent of source commits.
   4. **Decide whether the intermediary must land on source:**
      - Compare the rebased intermediary tip to the current source tip
        (`git log --oneline origin/<source>..<intermediary>` and
        `git diff origin/<source>...HEAD` on the intermediary).
      - **Diffs present** (target-only commits now under source's replayed
        history, conflict resolutions, or any tree/commit difference that
        would change source): **force-push** the intermediary tip onto
        **source** after the user **explicitly confirms** the force-push.
        Source must be `develop` or `staging`. Do **not** open an intermediary
        MR. Never force-push `main` or a feature branch. Then pull the
        updated source before continuing.
      - **No diffs** (intermediary tip matches source; rebase was a no-op
        because source already contains target's history): **skip** the
        intermediary entirely — delete the local/remote intermediary branch
        and continue. Do not force-push.
   5. Only after source and target share a unified history via the step
      above, proceed to the promotion branch.

3. **Inventory commits** — from the **updated** source tip, list what will
   move onto target; call out submodule pin bumps consumers must take after
   a human merges.
4. **Docs gate** — re-check the promotion set against this module's standards;
   generate or refresh missing/stale required docs; run `generate-mermaid`
   when flow or graph docs are in scope. Refuse to continue while the gate
   fails.
5. **Sync Confluence** — run `sync-docs-to-confluence` for every markdown and
   Mermaid page in the promotion set. **Wait until sync completes successfully**
   before opening or updating the promotion MR. On sync failure, stop and fix or
   waive with the user explicitly.
6. **Release ticket (PROD only)** — when source is `staging` and target is
   `main`, run `release-ticket` and save the draft where the user chooses.
7. **Cut the promotion branch from source** — only now. Name pattern
   `chore/promote-<source>-to-<target>` (for example
   `chore/promote-develop-to-staging`). Cut it from the **current** source
   tip (after any intermediary force-push). Do not cut it from target, and do
   not reuse the intermediary rebase branch as the promotion branch.
8. **`/review` (mandatory)** — run a-stack `/review` on the promotion branch
   **before** opening or updating the promotion MR. Address blocking feedback.
9. **Open or update the promotion MR** — target the deploy parent
   (**promotion branch → target**). Prefer **GitLab MCP** tools. When the
   consumer's a-stack profile defines GitLab CLI conventions, `glab` is
   acceptable for the same operations.
10. **Description** — use the full MR checklist from `docs/technical/git-workflow.md`
    (Summary, Scope, Behavior, Verification, Tickets, Risks and follow-ups,
    Docs). Promotion MRs must say which line is promoted, that histories were
    unified (intermediary force-pushed onto source or skipped with rationale),
    and what deploy job follows a human merge. Hyperlink Jira keys per that
    page.
11. **Stop for the human** — after green CI, docs gate, `/review`, and
    completed Confluence sync, tell the user the MR is ready. **Never** call
    GitLab merge / `accept_merge_request`, never arm auto-merge or
    merge-when-pipeline-succeeds, and never start merge trains. Deploy steps
    after a human merges: `docs/technical/deployment.md` and `ship-a-change`.

## Before you call it done

- Source was unified onto target via the intermediary rebase procedure
  (force-push onto `develop`/`staging` when diffs existed, or intermediary
  explicitly skipped when none did) **before** the promotion branch was cut.
- `/review` ran before the promotion MR was opened or updated.
- For `staging` → `main`, `release-ticket` produced a draft (or the user
  waived it explicitly).
- Promotion branch was cut from source (not target, not the intermediary) and
  the promotion MR targets the correct parent branch with the
  `docs/technical/git-workflow.md` description checklist.
- Docs and Mermaid in the promote set are current; Confluence matches.
- Confluence sync finished before the MR was treated as ready (or the user
  explicitly waived).
- User was told the MR is ready and the next manual deploy job for the target
  line — and that a human must merge.
