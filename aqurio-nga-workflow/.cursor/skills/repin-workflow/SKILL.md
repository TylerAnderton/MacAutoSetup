---
name: repin-workflow
description: >-
  Moves a LangGraph consumer's workflow/ submodule pin, re-runs the Cursor
  asset linker, and reports managed-asset compatibility. Use when pinning or
  moving the workflow submodule, or refreshing root .cursor symlinks after a
  workflow pin change.
---

# Repin workflow

This skill runs in a **LangGraph consumer** that vendors `aqurio-nga-workflow`
as a git submodule at `workflow/` (for example a centralized agent project).
Do not run it from inside the workflow repo alone, and do not run it from a
customer host that only pins `centralized/` — hosts use `repin-centralized`
instead (host `.cursor` links double-hop through `centralized/.cursor`).

## Preconditions

1. Confirm the repo root has a `workflow` git submodule (see `.gitmodules` and
   `CONSUMER.md`). If this checkout has no `workflow/` submodule, **refuse**.
2. Do not invent consumer-only Cursor assets as workflow edits. Unmanaged
   local names under `.cursor/` stay as ordinary files in the consumer.

## Steps

1. **Resolve the target.** Default is the workflow remote ref `origin/main`.
   If the user prompt names a SHA, branch, or tag, use that instead.

2. **Record the old pin.** Read the current submodule SHA the superproject
   records. Fetch the workflow remote. Check the submodule out at the target
   and stage the pin in the consumer. Do not treat the pin bump as done until
   the link refresh finishes.

3. **Refresh managed symlinks.** From the consumer root, run:

   ```bash
   workflow/scripts/link-cursor-assets.sh "$(pwd)" workflow
   ```

   That creates/repairs/prunes **managed** links only (`MANIFEST.yml` is the
   source of truth for skills, rules, commands, and agents). Stored symlink
   targets are **relative** paths only — never absolute. Unmanaged local
   `.cursor` entries are left alone. A managed name that is a real
   non-symlink file is a collision — stop and ask before deleting consumer
   content.

4. **Compatibility note.** Compare the old and new `MANIFEST.yml` managed
   sets. Report skills/rules/commands/agents **added** and **removed**.
   Mention any collision the linker refused. Do not edit workflow content
   here; open a workflow MR if a shared asset must change.

5. **Docs generation gate.** Check the consumer against this module's
   documentation and project-structure standards
   (`docs/technical/documentation.md`, annex schema, design-rules,
   invariants). Generate or refresh required consumer docs the new pin
   implies (annex headings newly required by the pin, Mermaid when graph/flow
   docs are in scope, instance pages listed as required). Refuse to treat the
   repin as done while required docs are missing or stale. Confluence sync is
   not newly mandatory on every repin; promote still owns that gate.

6. **Commits (instruct; do not commit unless the user asks).** Keep the pin
   bump separate from any consumer-only follow-ups:

   - `chore(deps): bump workflow submodule`
   - then any consumer annex / unmanaged Cursor fixes if needed

7. **Prove.** Confirm managed symlinks under `.cursor/` resolve into
   `workflow/.cursor/…`. Run the consumer's unit suite the way that project
   expects. No PHI, SIP telephone numbers, or secrets in the report.

## Before you call it done

- The submodule pin points at the approved target (default `origin/main`
  unless the user named another ref).
- `link-cursor-assets.sh` completed without unresolved collisions.
- Added/removed managed assets were reported.
- Required consumer docs for the new pin were generated or refreshed (or the
  gate explicitly reported what remains missing).
- Pin commit is prepared only when the user asks to commit.
