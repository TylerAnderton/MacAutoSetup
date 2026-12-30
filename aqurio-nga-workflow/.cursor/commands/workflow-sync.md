# Workflow sync

Consumer actions for the `workflow/` submodule pin. One slash command. The
first word after the command name is the action. Anything after that word
belongs to the action.

| You type | Action |
|---|---|
| `/workflow-sync` | List the actions below and wait. Do not pick one. |
| `/workflow-sync pin` | Move the pin to workflow `origin/main` (or to `<ref>` when named). |
| `/workflow-sync pin <ref>` | Resolve branch, tag, or SHA and stage that commit as the pin. |
| `/workflow-sync report` | Print the pin. Add `<ref>` to compare without moving anything. |

An unknown action gets the same list, then a stop. Do not guess an action.

Run from the LangGraph consumer root that vendors `workflow/`. If this
checkout has no `workflow` submodule, stop. The pin the consumer records is
always a commit SHA. A branch or tag only chooses that SHA.

Default pin target (when `pin` has no ref) is workflow **`origin/main`**,
matching `repin-workflow`.

## Shared rules

- Do not rewrite `.gitmodules` so the URL points at a floating branch.
- Do not commit, push, or open a merge request unless the user asks.
- Do not invent a ref name.
- After every successful `pin` move, re-run the linker:

  ```bash
  workflow/scripts/link-cursor-assets.sh "$(pwd)" workflow
  ```

## Resolving a ref

Used by `pin`, and by `report` when a ref was named. From `workflow/`:

```bash
git fetch origin
git rev-parse -q --verify "<REF>^{commit}"
```

Try, in order when helpful: the literal ref, `refs/tags/<REF>`, then
`origin/<REF>`. That prints a commit SHA when the name exists and peels to a
commit. Anything else is not usable.

When it does not resolve, say so and ask for another ref. Leave the submodule
where it is.

## pin

Check the validated ref out and stage the consumer pin.

1. Record the old pin from the consumer root: the gitlink `HEAD` records for
   `workflow`, not a dirty working checkout.
2. When the invocation has no ref, use `origin/main` after fetch.
3. Check the submodule out at the validated commit. Detached HEAD inside
   `workflow/` is expected. Confirm the consumer gitlink moves from the old
   SHA to the new SHA.
4. Run `workflow/scripts/link-cursor-assets.sh "$(pwd)" workflow`. Stop on
   non-symlink collisions for managed names.
5. Stage the pin. Do not commit yet. Proposed message, used only when the
   user asks to commit:

   ```text
   chore(deps): bump workflow submodule
   ```

6. Report added/removed managed assets vs the previous `MANIFEST.yml` when
   the old tree is still recoverable from the old SHA.
7. On this action only, the submodule checkout itself may change. Do not
   otherwise edit files inside the submodule.

Report consumer branch, ref, old SHA, new SHA, whether the pin is staged,
linker result, and managed-asset delta.

## report

Read the pin. Do not check out, stage, or edit.

1. Consumer branch: `git rev-parse --abbrev-ref HEAD` from the consumer root.
2. Old pin: the gitlink `HEAD` records for `workflow`.
3. When a ref was named, resolve it as above. That commit is the new SHA.
   Leave the submodule on its current checkout.
4. When no ref was named, the new SHA is the submodule's current `HEAD`.
5. Staged is yes when the index gitlink for `workflow` differs from the
   `HEAD` gitlink.

Print:

| Item | Value |
|---|---|
| Consumer branch | … |
| Ref | … |
| Old pin | … |
| New SHA | … |
| Staged | yes/no |

When the old pin and the new SHA are the same commit, say the pin already
matches.
