# Invariants (aqurio-nga-workflow)

Never-violate rules for this shared workflow module. Consumer graph
invariants live in each LangGraph project's own
`docs/technical/INVARIANTS.md` (annex path when different).

1. **Discovery is symlink-based.** Managed Cursor assets are listed only in
   `MANIFEST.yml` and installed with `scripts/link-cursor-assets.sh`. Do not
   rely on `AGENTS.md` pointers for Cursor discovery.
2. **MANIFEST is the single source of truth** for which skill dirs, rule
   files, and command files are managed. The linker creates, repairs, and
   prunes from that list alone.
3. **No write-through consumer edits.** Shared skills, rules, and commands
   change in this repo via MR, then consumers repin and refresh links. Do
   not treat a symlink target in a consumer checkout as the place to land a
   shared change.
4. **Unmanaged names stay local.** Engineers may add `.cursor` entries whose
   names are absent from `MANIFEST.yml`. The linker must never delete those
   real files or directories, and must refuse non-symlink collisions on
   managed names.
5. **No product instance hardcoding.** Skills and rules must not name a
   specific agent package (`agents/dso`, …), graph builder class, clinic or
   customer brand, or Confluence/GitLab ID. Those values come from the
   consumer annex schema.
6. **Hosts pin centralized only.** Customer overlays do not pin this module
   directly. Workflow arrives nested; host root links double-hop through
   the centralized `.cursor` tree.
7. **Default workflow pin is `origin/main`.** `repin-workflow` and
   `/workflow-sync pin` use that unless the user names another ref.
8. **No PHI, SIP telephone numbers, transcripts, or secrets** in skills,
   rules, docs, fixtures, or examples — **except** the single documented QA
   mock transfer destination in
   [`policy-maintenance.md`](policy-maintenance.md) (and a short pointer from
   [`deployment.md`](deployment.md)). Skills, llmwiki, fixtures, and other
   examples remain banned from arbitrary SIP TNs.
9. **Pytest owns script contracts.** `lucid_page.py` and the linker/manifest
   hygiene tests stay green; do not edit tests to force a pass.
