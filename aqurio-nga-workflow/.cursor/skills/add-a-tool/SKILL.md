---
name: add-a-tool
description: >-
  Adds or changes a LangChain tool the model can call to capture something
  from the caller (a date of birth, an intent, insurance details) and the
  handler and route that act on it. Use when the agent must collect a new
  field, when a tool's arguments change, or when the model calls a tool and
  nothing happens.
---

# Adding a tool

A capture is three pieces. Missing any one is an agent that asks a question
and ignores the answer.

| Piece | Where | Example |
|---|---|---|
| The tool: a Pydantic args model and a `@tool` | `agents/<agent>/sub_agents/tools/<name>.py`, exported from `sub_agents/tools/__init__.py` | `collect_date_of_birth.py` |
| Bound on the speaking node | `Settings.openai_call(self.name, tools=[…])` in the agent handler's `__init__` or `call` | `Hmihy` binds `detect_transfer`, `detect_intent` |
| Acted on | a `ToolHandler` that runs the `ToolNode` and writes the args into a state group, then a route that reads the group | `HmihyTools` writes `hmihy.detected_intent`; `HmihyRoute` reads it |

## Steps

1. Write the args model. `Field(description=…)` is the only documentation the
   model gets — say what counts, what does not, and the priority when two
   could apply (see `DetectIntentArgs`). Prefer a `Literal` to free text.
   No negative prompting in tool descriptions (see `docs/technical/design-rules.md`).
2. Validate shape in the tool or the handler (`DOB_COMPLETE_RE`,
   `PHONE_DIGITS_RE`); a model will return a partial value.
3. Bind it on the node that should ask. Keep `detect_transfer` bound on every
   speaking node — a caller can ask for a person at any point.
4. In the `ToolHandler`, read the call with
   `Helper.tool_call_args(ai_message.tool_calls, "<tool name>")` and write with
   `Helper.group_update(updates, "<group>", field=value)`. A new field goes on
   the group's `TypedDict` in `agents/<agent>/state/state_v1.py` and `agents/<agent>/state/state_v2.py`.
5. Route on the written field (`change-how-the-agent-decides`), including the
   branch for "the tool was not called" and "the value was invalid".

## Security and PHI

Tool arguments are caller-supplied: treat them as untrusted, validate before
using them in an EHR call, and never log them. A DOB or phone number is PHI.

## Before you call it done

```bash
pytest tests/unit/test_state_reducers.py tests/unit/test_graph_compile.py -q
pytest tests/unit -q --tb=short
```

Test the handler with a scripted `AIMessage` carrying the tool call
(`tool_calls=[{"name": …, "args": …, "id": …}]`) and assert the state group,
then the route key — including the malformed-argument case.
