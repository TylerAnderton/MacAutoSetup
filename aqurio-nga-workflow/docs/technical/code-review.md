# Code review (`/review`)

Internal branch review before a merge request uses the a-stack **`/review`**
skill. Reports live **outside any git worktree** so they are never committed by
accident.

## Repo profile

Consumers enable review by adding **`.cursor/a-stack.md`** (or
`.agents/a-stack.md` / `docs/a-stack.md` when that is the local convention).
The profile sections **`/review` reads** are:

- **Tracker** — Jira/GitLab base URL, project keys, read-only ticket fetch
- **Base** — default diff base (`develop`, `staging`, or MR target)
- **Gates** — commands that must pass before ship (pytest, pyright, CI parity)
- **Review** — report path, lens mapping, optional runtime recipe
- **Restricted data** — PHI, PCI, tokens: what must never appear in reports

## Report path

Write reports under the Cursor home reviews directory:

```text
~/.cursor/reviews/code-review-<slug>.md
```

`<slug>` is a ticket key (`CI-1234`), a kebab brief, or another stable id from
the branch. **Do not** write `docs/code-review-*.md` in the repo. Review
reports do **not** need a `.gitignore` entry; keeping them under `~/.cursor/`
is enough.

## When to run

Run **`/review` only when the user explicitly asks** — typically before opening
an MR or to review an existing MR branch. It is **not** part of the mandatory
`plan-a-change` / TDD loop and must not auto-run on promote, merge, or CI.

When the work is tied to a Jira ticket, the branch **must** carry that key
(`feature/CI-1234-Brief` per `docs/technical/git-workflow.md`). Use a kebab brief
(`feature/<kebab-brief>`) only when there is **no** ticket.

## Reviewer lenses (workflow module)

Portable read-only agents ship under `.cursor/agents/`:

| Agent file | Focus |
|---|---|
| `langgraph-reviewer` | Graph routing, state, tools, resume paths |
| `fastapi-host-reviewer` | Host routes, SSE, auth, deploy wiring |
| `security-reviewer` | OWASP surfaces, secrets, trust boundaries |
| `test-gaps-reviewer` | Missing or weak tests for changed behavior |

Each consumer **owns a filled domain lens** copied from
`.cursor/agents/domain-reviewer.md` (rename frontmatter, replace placeholders
with product glossary, invariants, and flow facts).

### Severity

For **voice agents**, grade findings **PHI-first**: exposure of caller health
data, transcripts, or identifiable audio metadata is Critical until disproven.
**PCI** checks are an optional consumer overlay in **Restricted data** when the
product handles card data; omit PCI lenses when not applicable.

## Example `Review` profile snippet

Portable defaults — replace tracker URLs and gate commands with consumer facts:

```markdown
## Review

- **Report path:** `~/.cursor/reviews/code-review-<slug>.md`
- **Lenses (always):** `langgraph-reviewer`, `security-reviewer`, `test-gaps-reviewer`
- **Lenses (when host touched):** `fastapi-host-reviewer`
- **Lenses (consumer):** `<your-domain-reviewer-name>`
- **Cannot validate here:** live EHR, telephony, production mgmt
```

## Related docs

- Branch and MR checklist: [`git-workflow.md`](git-workflow.md)
- Tests bar: `.cursor/rules/tests.mdc`
- Shipping after review: `ship-a-change`