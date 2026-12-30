---
name: plan-a-change
description: >-
  Plans a non-trivial change before any implementation — intake questions,
  optional worktree, a spec-only plan under the Cursor plans directory, and a
  human approval gate. Use when starting a feature, a non-obvious bugfix, or
  a multi-file refactor. Skip for typos and single-line tweaks.
---

# Plan a change

Team phase order lives in `.cursor/rules/workflow.mdc`. This skill is the
detail for intake through plan approval. Implementation is
`implement-with-tdd`.

## Steps

1. **Skip if trivial.** Typo, single-line fix, or config tweak: do not run this
   skill. Everything else needs a plan.

2. **Intake.** Ask until settled:
   - every requirement that is unclear;
   - whether to use a worktree (soft ask — see `references/worktree.md`);
   - whether to delegate to subagents (soft ask; default inline).

   When session IDs appear in the prompt or a resolved ticket, run
   `fetch-session-transcripts` and save them **before** intake or planning
   continues.

   Prefer the **Atlassian MCP** for Jira tickets. Prefer **GitLab MCP** (or
   `glab` when matching a-stack) for GitLab MRs, issues, and pipelines — GitLab
   does not fetch Jira. Branch/MR/commit rules: open `docs/technical/git-workflow.md`
   and use the MR description template in `.cursor/rules/git-workflow.mdc`.

3. **Branch and worktree.** If the user chose a worktree, follow
   `references/worktree.md` and `docs/technical/git-workflow.md` (Jira key plus CamelCase
   brief, or kebab brief with no ticket). Prefer a sibling directory next to
   the main checkout and create the branch with the worktree.

4. **Write the plan** as a markdown file in the Cursor plans directory under
   the home folder (for example a file named for the brief). Spec only:
   - behavior and acceptance criteria;
   - files by path;
   - names and interfaces in prose;
   - test cases;
   - docs updates the change needs (`docs/technical/documentation.md`, `ship-a-change`).

   No code blocks. One linear flow: plan, approval, RED, test approval, GREEN
   (code and required docs in the same change), code review of that whole
   diff (docs included), stop. Break into separate tasks only when those
   tasks are for subagent delegation. Write so a weaker model can implement
   without the planning conversation. When the change alters graph structure
   or call flow, include Mermaid in the plan (or an explicit pointer to
   charts that `generate-mermaid` will refresh). Prefer Mermaid / Lucid when
   diagrams are needed. Note CLI fixtures under
   `tests/<fixtures>/<clinic-or-agent>/<task-or-purpose>/` when behavior needs
   them (never `tickets/`; never an `input/` subdirectory — default site
   fixture may still be `…/<site>/input.json` at the site root). Optional
   `/review` is user-request only — do not auto-invoke it.

5. **Plan approval.** Stop. Do not implement until a human approves the plan.
   Reviews block until a human decides; never treat silence or a timeout as
   approval. Do not prescribe a review product.

6. **Pause after approval (soft).** Tell the user the plan path. Copy the
   approved plan to the Obsidian destination when intake named one. Prefer
   pausing for a model switch (compact or summarize, then continue) rather
   than starting code in the same turn, unless they explicitly say to continue
   now. **Do not write a separate handoff markdown** for that pause — the
   approved plan is the handoff artifact. (The a-stack `handoff` skill remains
   fine for other situations.)

## Before you call it done

- An approved plan file exists in the Cursor plans directory.
- The user has said to continue (or explicitly waived the pause).
- No separate handoff document was written for the model-switch pause.
- No production code or tests from this change exist yet — that is
  `implement-with-tdd`.
