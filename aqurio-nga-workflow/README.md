# aqurio-nga-workflow

Shared Cursor skills, rules, commands, and process docs for NGA LangGraph
agent projects. Current module version is in the root [`VERSION`](VERSION)
file. Consumers vendor this repo as a git submodule at `workflow/` and
install per-entry symlinks so Cursor discovers the assets at the workspace
root.

Customer overlays do **not** pin this module directly. They pin a centralized
LangGraph consumer; workflow arrives nested as `centralized/workflow/`. Host
root `.cursor` links double-hop through `centralized/.cursor`.

## Initialize (first time on a LangGraph consumer)

1. Add the submodule and pin a SHA:

   ```bash
   git submodule add <workflow-remote-url> workflow
   git submodule update --init --recursive
   ```

2. **Bootstrap Cursor links once** (required before `repin-workflow` /
   `/workflow-sync` are discoverable at the consumer root):

   ```bash
   workflow/scripts/link-cursor-assets.sh "$(pwd)" workflow
   ```

3. Commit the resulting symlinks under `.cursor/`.
4. Fill `docs/technical/workflow-annex.md` using
   [`docs/technical/consumer-annex-schema.md`](docs/technical/consumer-annex-schema.md).

Full checklist: [`CONSUMER.md`](CONSUMER.md).

## Maintain

After workflow pin moves, prefer the skill or slash command (they re-run the
linker):

- Skill: `repin-workflow` (default target `origin/main`)
- Command: `/workflow-sync pin` or `/workflow-sync pin <ref>`

Do not hand-edit managed symlink targets as part of a consumer change. Change
shared assets here, merge, repin, refresh links.

## Layout

| Path | Role |
|---|---|
| `.cursor/skills\|rules\|commands\|agents/` | Shared Cursor assets (relative symlinks) |
| `MANIFEST.yml` | Managed symlink set (source of truth) |
| `scripts/link-cursor-assets.sh` | Create/repair/prune managed relative links |
| `scripts/workflow_catalog.py` | Shared catalog constants |
| `docs/` | Index plus `technical/` and `non-technical/` process pages |
| `AGENTS.md` | Process catalog / read order |
| `CONSUMER.md` | Vend/pin checklist and write-through warnings |
| `tests/` | `lucid_page.py` + Cursor asset / docs honesty tests |

## Develop this module

```bash
python3 -m venv .venv
.venv/bin/pip install pytest pyright pyyaml
.venv/bin/pytest
.venv/bin/pyright
```

Branches follow `docs/technical/git-workflow.md` (`develop` / `staging` / `main`). No
deploy CI in this repo.
