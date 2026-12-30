---
name: change-what-the-agent-says
description: >-
  Changes the words the agent speaks — system prompts, fixed lines, and the
  bilingual greetings — without touching routing. Use when changing wording,
  tone, what a step asks for, a canned line, or the Spanish version of any of
  them.
---

# Changing what the agent says

The agent speaks from two places. Find which one owns the line before editing.

| What you hear | Where it lives |
|---|---|
| Anything the model composes (questions, confirmations, small talk) | `agents/<agent>/sub_agents/prompts/<area>.py` — one `…Prompt(AgentPrompt)` class per speaking node, text in its `build` classmethod |
| A fixed line said while a lookup runs, or a status line | `agents/<agent>/utils/settings.py` — `Settings.agent_settings["<node>"].canned_messages`, an `en` and an `es` per `CannedMessage` |
| How every node speaks (numbers as words, dates spoken, no emojis) | `AgentPrompt.prefix` in `agents/<agent>/sub_agents/prompts/__init__.py` — shared by all nodes; change it last and deliberately |

## Prompt craft (always)

- Prefer **removing or shortening** instructions over adding new ones when
  the same behavior can be achieved by deletion or consolidation.
- No negative prompting: do not add banned-phrase lists or “do not say …”
  catalogs. They bloat the prompt and do not steer reliably. See
  `docs/technical/design-rules.md`.
- Spoken messages spell out numbers as words (one, two, fifteen, …), matching
  `AgentPrompt.prefix`.

## Steps

1. Find the node. Its handler is in `agents/<agent>/sub_agents/<area>.py` and
   calls `<Something>Prompt.render(...)` inside `call`; that class is the file
   to edit. The node name is its key in `AgentGraph.NODE_TYPES`.
2. Edit the text in `build`. Keep both languages in step — most prompts carry
   an English and a Spanish variant side by side (see `HmihyAgentPrompt`).
3. A new value in the prompt is a new keyword argument on `build` **and** on
   the `render(...)` call in the handler. `AgentPrompt.render` drops keywords
   `build` does not accept, so a typo is silent — the value simply never
   arrives. `language` and `healthcare_vertical` are injected from state for
   you.
4. Interpolate only policy and state the call already verified (agent and
   clinic names, appointment slots). Never paste the caller's raw words into a
   system prompt: that is prompt injection, and a security bug here.
5. Rephrase, don't script. The prefix tells the model to rephrase example
   lines; if a line must be verbatim, say so in the prompt.

## Before you call it done

```bash
pytest tests/unit/test_prompt.py tests/unit/test_language_forwarding.py -q
pytest tests/unit -q --tb=short
```

Then hear it: `run-and-debug-the-agent` has the CLI loop with a clinic
fixture. Check both languages if you touched a bilingual block. Do not paste a
rendered prompt with patient data into a log, a test fixture, or a commit.
