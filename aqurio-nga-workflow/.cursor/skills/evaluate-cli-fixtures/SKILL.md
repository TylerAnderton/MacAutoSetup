---
name: evaluate-cli-fixtures
description: >-
  Runs the agent CLI against fixtures for the current feature or fix and
  judges whether the original defect is resolved, allowing for LLM wording
  variance. Use when GREEN unit tests are in, or when validating a fix against
  CLI or QA-derived utterances.
---

# Evaluate CLI fixtures

Fixture user utterances are fixed. Agent replies vary. Judge the **defect or
requirement**, not golden-string wording.

How to invoke the agent CLI and read state: `run-and-debug-the-agent`. Do not
duplicate host setup here.

## Analysis file

Write the evaluation analysis to a markdown file **alongside the plan** for
this change (same directory as the approved plan under the Cursor plans
folder).
Name it from the plan stem by appending `-cli-eval` before the extension
(if the plan is named for the brief, the analysis file is that same stem
plus `-cli-eval`). **Update that one file in place** on every iteration —
overwrite verdicts and notes; do not copy it or append new dated sections.

## Report schema

The analysis file must include:

1. **Overview** — overall pass / fail (and inconclusive count when any).
2. **Per-fixture table** — fixture path or id, run count, pass/fail rate, brief
   experience summary.
3. **Representative CLI snippets** — short excerpts that justify pass or fail
   (not golden-string equality).

## Pipeline from runtime evidence

When suites are seeded from QA sessions, the intended path is:

1. `fetch-session-transcripts` (history endpoint)
2. `seed-test-suites` (suite JSON / `run_config`)
3. this skill (`evaluate-cli-fixtures`)

Do not invent a second pipeline. Consumers may keep local helpers during
transition; prefer the shared skills once available.

## Steps

1. Identify the fixtures for this change. Use that agent's documented fixture
   root under `tests/<fixtures>/<clinic-or-agent>/<task-or-purpose>/` (never
   `tickets/`; never an `input/` subdirectory — site default may still be
   `…/<site>/input.json`).
2. Run the text CLI against those fixtures with **full network** so OpenAI
   calls succeed. Pass `--log-level DEBUG` into the **agent CLI** (required
   for evaluate runs). You *may* also pass a debug log level into pytest when
   diagnosing the harness; that is optional and not required for a normal
   evaluate. If the Cursor sandbox blocks the run, retry with unrestricted
   network rather than declaring the agent broken.
3. Compare outcomes to the original defect or acceptance criteria:
   - **pass** — the issue is resolved; wording may differ from earlier runs.
   - **fail** — behavior is still wrong (wrong route, wrong promise, stuck
     loop, missing handoff, and similar).
   - **inconclusive / likely LLM variance** — wording differs but the
     behavior looks right; re-run once before treating it as a code failure.
4. Record each fixture's verdict and brief rationale in the analysis file
   (in place), including the overview, table, and snippets above. On a
   fixable fail inside the approved plan: iterate implementation, re-evaluate,
   and refresh that file until GREEN. If significant code changes beyond the
   plan are still required, stop and start a new `plan-a-change` round.
5. Never "fix" a variance false negative by editing unit tests or fixtures
   to match a bad agent reply. Prefer another CLI run or a clearer
   requirement check.
6. When writing or updating JSON fixtures, use `ensure_ascii=False` (real
   Unicode); do not leave `\uXXXX` escapes in committed files.

## Before you call it done

- CLI ran with network access (sandbox retried if needed) and `--log-level
  DEBUG` on the agent CLI (pytest debug optional).
- The analysis file beside the plan is current (latest iteration only) and
  matches the report schema.
- Each fixture has an explicit pass / fail / inconclusive verdict tied to the
  defect, not to exact wording.
- Failures that need a new plan are escalated; in-scope fails were iterated
  to GREEN or still open with a clear next step.
