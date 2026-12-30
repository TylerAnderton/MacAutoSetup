---
name: run-and-debug-the-agent
description: >-
  Runs the agent graph locally and finds out why a call did something unexpected
  — the text CLI with clinic fixtures, state inspection, tracing, the FastAPI
  and Functions hosts, and which backends are real. Use when talking to the
  agent by hand, replaying a fixture, reading a thread's state, or debugging a
  wrong turn, a loop, or a crash.
---

# Running and debugging the agent

## Set up (pip, not uv)

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -U pip && pip install -r requirements.txt pytest pyright==1.1.411
cp example.env .env
```

`requirements.txt` pins the `aqurio` wheel from the private registry. A 404 on
install usually means you are off the VPN, not that the package is missing.

## Which backends are real

| `MODE` | EHR |
|---|---|
| `DEV` | `AsyncMockEHRService` — no network, deterministic |
| anything else (`TEST` in QA, `LIVE`) | the vendor client for `policy.integrations[0].id` |

The model is always real (Azure OpenAI from `.env`). Start with `MODE=DEV`.

## Talk to it

```bash
python app.py                                        # default fixture path for the agent
python app.py tests/<fixtures>/<site>/schedule       # pick a fixture (task folder)
python app.py tests/<fixtures>/<site>/input.json --trace
python app.py tests/<fixtures>/<site>/schedule/001.json --trace
python app.py inspect <thread_id>                    # checkpointed state
```

Site default fixtures live at `…/<site>/input.json` (filename). Task-specific
fixtures live in sibling folders such as `…/<site>/schedule/`.

`--trace` prints OpenTelemetry spans; each handler's span is its `name`, so
the span list is the path the call took. Langfuse export is opt-in and QA-only
(`langfuse_sampling`, see `example.env`). `configure_langfuse()` runs from the host when that flag is set.
Langfuse gets only agent spans: one named trace per HTTP turn, or per CLI
session when the CLI runs with `--trace` (without it there is no turn span and
each node lands in its own trace). Prompts and replies appear only with
`langfuse_capture_content` on (synthetic traffic only).

Hosts: `uvicorn app:fastapi --factory --port 8080` (needs a platform JWT or
`AUTH_TOKEN`), or `func start` for the Functions host that production runs.

## Reading a wrong turn

- **Greeted again / restarted** → `route_entry` did not resume: is the node in
  `_RESUME_AGENTS`, and did it set `active_agent`?
- **Loops until the recursion limit** → a route falls through to the node it
  came from; the key it reads is never written.
- **Transferred unexpectedly** → `StateHelper.threshold_exceeded` (per-node
  `threshold_count` in `Settings.agent_settings`), a run of blank `...`
  utterances (`Settings.no_utterance`, default 3 then `transfer_agent`), or a
  policy gate (`Helper.is_intent_enabled`, `Helper.intent_businessrule_check`).
- **Right words, wrong clinic backend** → integration id not in
  `EHR_BY_INTEGRATION_ID`; see `onboard-a-site`.

Then `change-how-the-agent-decides` for the fix.

## Never

Paste a real caller's transcript, number, or state dump into a fixture, an
issue, or a chat. Reproduce with a synthetic fixture instead.
