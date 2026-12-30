---
name: bump-the-sdk
description: >-
  Moves the agent to a new published aqurio SDK version — reading what changed,
  re-pinning, and proving the graph still behaves. Use when a new SDK release
  is out, when a fix is needed from the SDK, or when a platform change should
  go to aqurio-nga-sdk instead of here.
---

# Bumping the SDK

The agent consumes the SDK as the published wheel pinned in `requirements.txt`
(`aqurio[functions, fastapi]==<version>`). There is no SDK source in this
repo (ADR-0001). A platform change is made in **aqurio-nga-sdk**, released
there, then pinned here — never patched locally.

## Steps

1. Read the SDK changelog (aqurio/CHANGELOG.md in the aqurio-nga-sdk repo)
   from your current pin to the new version. Note anything that changes a contract
   the agent relies on. Recent examples:
   - `0.20260923.1`: KPI posts moved off the turn path.
   - `0.20260923.2`: agent-host session and history endpoints removed; use
     aqurio-nga-mgmt or `python app.py inspect`.
   - `0.20260929.1`: with a JWT, the claim `cid` replaces the body
     `customer_id` on the stream route.
2. Change the pin in `requirements.txt` only, then reinstall into a clean
   venv: `pip install -r requirements.txt` (on the VPN).
3. Search the agent package for every API the changelog touches and adapt call sites.
4. Run everything CI runs (`understand-the-tests`), then a CLI pass over one
   fixture per clinic you can reach in `MODE=DEV`.
5. If the changelog touches the worker contract, tenancy, or hosts, check
   `docs/technical/INVARIANTS.md` and the ADRs still hold; update `docs/llmwiki` via the
   `llmwiki` skill when the NGA map changed.

Commit as `chore(deps): bump aqurio to <version>` and list the contract
changes you adapted to in the MR description.

## Before you call it done

```bash
pip show aqurio          # the version you pinned
pytest tests/unit -q --tb=short
pyright
```

A new pyright error after a bump is often a type the SDK tightened; fix the
call site rather than ignoring it.
