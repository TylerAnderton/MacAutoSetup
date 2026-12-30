# Consuming aqurio-nga-workflow

For LangGraph agent projects (centralized-style graphs). Not for the LiveKit
worker.

## Vend and pin

1. Add git submodule `workflow/` pointing at this remote; pin a **merged**
   commit (not an unmerged feature tip). The module's semver is in root
   `VERSION` on that commit.
2. `git submodule update --init --recursive`.
3. Bootstrap links (one-time, until skills are root-discoverable):

   ```bash
   workflow/scripts/link-cursor-assets.sh "$(pwd)" workflow
   ```

4. Commit managed symlinks under `.cursor/`.
5. Add `docs/technical/workflow-annex.md` and fill every heading in
   [`docs/technical/consumer-annex-schema.md`](docs/technical/consumer-annex-schema.md).
6. Keep a thin product `AGENTS.md` that points at `workflow/AGENTS.md` plus
   local annex / instance docs. Do not hollow-copy process guides that live
   under `workflow/docs/technical/` and `workflow/docs/non-technical/`.

## Maintain

| Actor | Entry | What it refreshes |
|---|---|---|
| Centralized consumer | `repin-workflow` / `/workflow-sync` | `workflow/` pin + `.cursor` → `workflow/.cursor` |
| Customer host | `repin-centralized` / `/centralized-sync` | `centralized/` pin + host `.cursor` → `centralized/.cursor` (double hop) |

Hosts stay ignorant of `workflow/`. They never need to run this linker with
the workflow tree as the link source unless debugging the nested module.

Host-mode linker example (usually invoked by the extended host pin skill):

```bash
workflow/scripts/link-cursor-assets.sh "$(pwd)" centralized/workflow \
  --link-source centralized/.cursor
```

(When the host has no direct `workflow/` path, run the copy that lives under
`centralized/workflow/scripts/…` with `--link-source centralized/.cursor`.)

## Write-through warning

Editing a managed asset through a symlink modifies the workflow submodule (or
dirties `centralized/` / `workflow/` on a host). Change shared skills/rules
in an `aqurio-nga-workflow` MR, merge, repin, re-run link refresh. Do not
hand-edit managed names as part of a consumer or host change.

Engineers **may** add unmanaged local skills/rules/commands under `.cursor/`
with names **not** listed in `MANIFEST.yml`. Those stay ordinary files tracked
in the consumer/host repo.

## Linker behavior

`scripts/link-cursor-assets.sh`:

- Creates missing managed symlinks (skills, rules, commands, **agents**)
- Stores **relative** symlink targets only (never absolute paths)
- Repairs wrong or absolute targets back to correct relative links
- Prunes stale managed symlinks (symlinks into the workflow/link-source tree
  whose names are no longer in `MANIFEST.yml`)
- Never deletes unmanaged local real files/dirs
- Refuses non-symlink collisions on managed names (exit non-zero)
