---
name: implement-with-tdd
description: >-
  Implements an approved plan with TDD — failing tests and human approval
  before production code, then green suite, pyright, and code review that
  includes any doc updates in the same change. Use when implementing a planned
  feature or bug fix. Skip only when the user waives TDD for a throwaway or
  generated change.
---

# Implement with TDD

Team phase order lives in `.cursor/rules/workflow.mdc`. This skill is the
detail from RED through code review (docs included). Planning is
`plan-a-change`. Commit only when the user asks (`commits.mdc`).

Python steps (pytest, pyright) apply when the project has a `pyproject.toml`
(this repo does). Formatting and linting follow the project's own config.

## Steps

1. **Start from an approved plan** (or an explicit user override). Do not
   invent scope beyond the plan.

2. **RED.** Write failing tests following `references/tdd-discipline.md` and
   `references/writing-good-tests.md`. For graph tests, also follow
   `tests.mdc` and `understand-the-tests`. Run the new tests and confirm they
   fail for the right reason (feature missing, not a typo).
   - Put constants in the module where they should live and **import** them
     into the test. Do not hardcode those production constants only in the
     test file — including when the production module does not exist yet
     (create the constant home first, then fail the behavior test).
   - For QA session defects or fixture-driven bugs, add or update CLI
     fixtures under that agent's fixture root as
     `tests/<fixtures>/<clinic-or-agent>/<task-or-purpose>/` (never
     `tickets/`; never an `input/` subdirectory — site default may still be
     `…/<site>/input.json`). Write fixtures with RED when behavior lacks
     coverage. Do not assume every agent uses the same tree.
   - Never hardcode absolute calendar dates, fixed “today”, or ages; derive
     relative ranges from `Helper.clinic_now` (or the test support
     equivalent).
   - Write committed JSON with `ensure_ascii=False` (real Unicode); do not
     leave `\uXXXX` escapes. Do not assert on system-prompt or
     tool-description string contents.
   - Prefer GitLab MCP; `glab` allowed when matching a-stack. Branch/MR rules:
     `docs/technical/git-workflow.md`. Optional `/review` only on explicit user request.

3. **Formatter noise before RED review.** Inspect the unstaged RED diff for
   silent formatter churn (whitespace, import reorder, unrelated rewrap).
   Revert the noise or stop and ask the user. Do not open RED review until
   this is done. If you skip this step, do not clean the noise later.

4. **Approve the RED tests** before any production code. Stop for a human
   decision. Never treat silence or a timeout as approval. Do not prescribe a
   review product.

5. **Implement** the minimal code to pass, per the delegation preference from
   planning (default inline). Do not make formatting-only edits unless the
   user asked. If the change is non-trivial (behavior, public API, config,
   architecture), update the docs in the **same** change per
   `docs/technical/documentation.md` and `ship-a-change`. Typos, internal
   refactors, and test-only changes are exempt.

6. **GREEN.** Run the project's whole unit suite. Here that is
   `pytest tests/unit`. If anything fails, fix the implementation, never the
   tests. When the change has CLI fixtures for the behavior, run
   `evaluate-cli-fixtures` (full network) and iterate in-scope fails to
   GREEN; escalate out-of-plan work with a new `plan-a-change`.

7. **Type check.** After GREEN, run pyright on the files you touched
   (`.cursor/rules/pyright.mdc`). Fix errors your change introduced. Report
   pre-existing errors without fixing them.

8. **Formatter noise before code review.** Same check as step 3 on the
   unstaged implementation diff (code and docs). Do not open GREEN code
   review until this is done. If you skip it, leave the noise for the rest of
   the change.

9. **Code review.** Blocking human review of the unstaged change, **including
   any doc updates in that diff**. When opening the review, include a short
   plain-language explanation of what changed and why. When the worktree is
   outside the session directory, pass that worktree path into the review
   command the engineer uses. New files may need an intent-to-add so they
   appear in an unstaged diff. Iterate until the review is clean.

10. **Stop.** Do not commit unless the user asks. Do not push or open an MR
    unless asked.

## Hard rules

- No production code without a failing test first (see
  `references/tdd-discipline.md`).
- Never edit tests to force a pass.
- Never strip formatter noise after a RED or GREEN code review that already
  included it, and never as a last pass before commit.
- Never modify skills installed by plugins or the skills CLI.

## Before you call it done

```bash
pytest tests/unit/test_<area>.py -q --tb=short
pytest tests/unit -q --tb=short
```

Then pyright on touched files (and `compileall` when you touched under
`agents/`). Required docs for the change are updated in the same diff and
covered by the GREEN code review.
