# Design rules

These are never-violate rules for work in the annex agent package and for
host overlays that extend it. A sentence that says otherwise is the
exception. Cursor-rule enforcement of this page is a later change. Follow
the page now.

An overlay may replace the module that owns the behavior. `AgentGraph` in
`agents/<agent>/graph_builder.py` is the wiring. `agents/<agent>/graph.py` late-binds
whichever `AgentGraph` the overlay exported. A helper, prompt, tool, node, or
EHR client is overridden in that module, not by editing `AgentGraph`.

## Where code lives

- Host-specific behavior is implemented in that host repository, as an override or an addition to a shared class or function. Document overlays in the consumer-owned overlay docs named in the annex.
- An overlay file must not import the module it replaces through `agents.<agent>…`. That import resolves to the overlay. A module-level class based on `Overlay` (or with no bases) subclasses the base class of the same name. Do not add unused `Name = _base.Name` aliases for symbols the overlay never references. Document overlays in the consumer-owned overlay docs named in the annex.
- **No import-only re-exports.** Do not import a symbol solely to re-export it from another module. Callers import from the defining module.
- LLM nodes (nodes that speak through a model) live in `agents/<agent>/sub_agents/`. Non-LLM nodes live in `agents/<agent>/nodes/`.
- Prompts for a sub-agent live in `agents/<agent>/sub_agents/prompts/`. LangChain tools live in `agents/<agent>/sub_agents/tools/`.
- A sub-agent module uses the section headers `Agents`, `Tools`, and `Routes`, each between the existing dashed rules. Include a section only when that module has that kind of class.
- Platform behavior that belongs on a class inherited from the `aqurio` SDK is changed in **aqurio-nga-sdk**, then the pin in this repo is bumped. Do not fork those base classes here.
- EHR call sites use `AsyncEHRService(state)` from `agents/<agent>/integration/ehr_factory.py`. `MODE=DEV` always returns the mock, with synthetic data.
- **Purpose comments and docstrings.** Non-obvious consumer code (handlers, routers, integrations) gets a brief comment or descriptive docstring that explains purpose and reasoning. Prefer clarity over volume; no comment noise.

## List Management lookups

All List Management list lookups in consumers (policy lists or any other LM
list, for any reason) go through that project's **`PolicyLookup`** pattern
(typically consumer-local). Do not bypass it with ad-hoc LM clients or
one-off HTTP helpers. Skills that touch List Management cite this rule.

## Graph shape

- Graph edits stay small and follow the flow in the consumer
  `docs/technical/agent-flow.md`. Do not add a route that cannot happen, or a
  route that repeats an edge already taken.
- A conditional edge is keyed by the string the router returns. Ending the turn is `"end"`, mapped to `END`.
- Every router over a backend outcome has a failure branch. The usual failure is a `transfer_handoff_agent_*` node. Falling through to the node the caller came from leaves them stuck.
- A node that ends a turn to wait for the caller must be listed in `AgentGraph.RESUME_AGENTS`, and that turn must leave `active_agent` set to that node's name. `route_entry` returns `active_agent` only when the name is in that set. A name outside the set falls through to business-state routing. Checkpointed `active_agent` alone does not resume the node.
- `claim_active_agent` (SDK `StateHelper`) is what writes `active_agent`. Speaking handlers that end the turn have to leave it set, either through the SDK handler or an explicit claim.

## LLM calls and tool choice

- LLM calls that speak to the caller run only inside **AgentHandler** nodes (the
  speaking handlers under `agents/<agent>/sub_agents/`). Do not call the chat
  model from arbitrary helpers, tools, or route handlers.
- Set `tool_choice="required"` (or the SDK equivalent) **only** where that node
  must force a tool call. It is not a global default.

## Decision models (`TypeSafeCall`)

Use an SDK **decision model** / `TypeSafeCall` when the graph needs a **typed
classifier** over text or messages that returns **probabilities** (or a discrete
label), not when you need conversational reply generation. Prefer decision
models for yes/no or multi-class questions that drive routing; keep chat
generation for spoken turns.

Rules for decision models over **user speech**:

- Every such model includes an **`unanswered`** label (or equivalent) so the
  graph can tell silence / non-answers apart from classified intents.
- Do **not** add helper gates that skip calling the decision model.
- When the label is `unanswered`, route back to the **speaking node** to
  re-prompt — do not invent a side path that drops the caller.

Full guide: Confluence
[Support for Decision Model](https://advantone.atlassian.net/wiki/spaces/AET/pages/4951441451/Support+for+Decision+Model)
(`Support+for+Decision+Model`). Skills that add classifiers or change how the
agent decides (`change-how-the-agent-decides` and peers) cite this section.

## Tools

- A tool the model may call is bound on the speaking agent (`Settings.openai_call(..., tools=[...])`) and named by the route that runs after that agent. A bound tool the route does not name is dropped. `RouteControllerToTools` returns `"end"` for an unknown tool name.
- `detect_transfer` stays bound on every speaking node. A caller can ask for a person at any point. The route checks it before the domain tool.

## State

- Group merge behavior is the SDK: `merge_group` and `replace_group` from `aqurio.agent.build.lang_graph.core.state`. Read groups with brackets and fields with `.get`, as `agents/<agent>/state.py` describes. Top-level scalars such as `active_agent` have no reducer.
- A new group needs a `TypedDict`, a field on `AgentState`, and a reducer. Without the reducer LangGraph drops the write.
- A new field on an existing group is a change to that `TypedDict`. Add a field only when the call cannot be represented any other way. Question every state-schema change.
- `customer_id` is the healthcare provider this agent is built for. Policy sets it. It is never taken from what the caller says. Caller text is untrusted input to prompts and tools.
- Do not call `datetime.now()`. The clinic clock is `Helper.clinic_now(state)`. The host clock is wrong on a UTC container. The only clock read is inside `Helper.clinic_now`.

## Prompts

- Prefer removing or shortening prompt instructions over adding new ones when the same behavior can be achieved by deletion or consolidation.
- **No negative prompting:** do not add banned-phrase lists or “do not say …”
  catalogs to prompts. They bloat context and do not steer reliably. Always-on
  rule: `.cursor/rules/prompting.mdc`. Prompt-authoring skills
  (`change-what-the-agent-says`, `add-a-tool`, `add-a-sub-agent`) cite this
  page and that rule.
- Spoken messages spell out numbers as words (one, two, fifteen, and so on), matching the shared prompt prefix practice in `agents/<agent>/sub_agents/prompts/__init__.py`.

## Tests and prompts

- Pytest suites live under the consumer (and this module) **root-level
  `tests/`** directory (for example `tests/unit/`). Do not park the suite
  under the agent package or other nested trees.
- New or changed behavior in `agents/<agent>/` has unit tests. Build state with `tests/support.py`. Do not call live OpenAI, EHR, Azure, or Langfuse.
- A prompting test that only checks for a single word or a short phrase is trivial. Do not add those tests, and do not treat them as evidence that a prompt is correct. Assert the route taken, the state written, or a rule the prompt establishes — **never** assert on system-prompt or tool-description string contents (always-on: `.cursor/rules/prompting.mdc`).
- Never hardcode absolute calendar dates, fixed “today”, or ages in tests. Derive relative ranges from `Helper.clinic_now(state)` (or the test support equivalent).
- When writing or updating JSON fixtures or policies from parsed data, write JSON with `ensure_ascii=False` (or equivalent) so committed files keep real Unicode characters — do not leave `\uXXXX` escapes such as `\u2014`.
- Before an MR, `pytest tests/unit` and `pyright` are green. See [git-workflow.md](git-workflow.md).
- Maintained diagrams are **Mermaid** (and Lucid where already used).

## Diffs and formatters

- Do not make formatting-only edits unless asked.
- Silent formatter churn (whitespace, import reorder, unrelated rewrap) is diagnosed in the implementation cycle **before** RED or GREEN code review: inspect the unstaged diff, revert the noise or stop and ask, then open review. Detail: `.cursor/skills/implement-with-tdd/SKILL.md` and `.cursor/rules/workflow.mdc`.
- If that diagnosis was skipped and a review already included the noise, leave it. Do not strip formatter noise after review or as a last step before commit.

## Logging

- Do not log PHI or SIP telephone numbers. Do not put them in fixtures, metrics, spans, or the wiki.
