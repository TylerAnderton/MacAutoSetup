# Branch and worktree convention

Always ask whether to use a worktree. It is not required for every task.

Branch names are defined in `docs/technical/git-workflow.md` (source of truth):

- With a Jira key: `feature` or `fix`, then slash, then the key, then a
  CamelCase brief (for example `feature/CI-1234-AddRetryLogic`).
- Without a Jira key: `feature` or `fix`, then slash, then a kebab brief
  (for example `feature/workflow-skills`).

The worktree identifier is the Jira key when there is one, otherwise the
kebab brief (the part of the branch name after the slash).

## Location (preferred)

Do not use a nested `worktrees/` folder inside the repo. Prefer a sibling of
the main checkout, named `<main-checkout-dir>-<identifier>`. For a checkout
at `…/aqurio-nga-example-agent` and identifier `plan-and-tdd-workflow`, the
worktree is `…/aqurio-nga-example-agent-plan-and-tdd-workflow`.

## Create it

Prefer creating the branch and worktree together from the tip of the branch
you will merge into (`develop`, or a parent feature branch — never `main`;
see `docs/technical/git-workflow.md`):

```bash
git worktree add -b <branch> "<main-checkout-parent>/<main-checkout-dir>-<identifier>" <start-point>
```

Do all work for the task in that worktree. When the session directory is the
main checkout, use absolute paths into the worktree and `git -C <worktree>`,
and pass the worktree path into whatever review command the engineer uses.
