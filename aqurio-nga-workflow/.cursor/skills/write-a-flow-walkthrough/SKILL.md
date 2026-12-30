---
name: write-a-flow-walkthrough
description: >-
  Writes a layperson-readable walkthrough of a caller flow, grounded in
  the graph and cross-checked against the code, with a mismatches section.
  Use when documenting a scheduling or other intent path before a Lucid
  diagram, or when the user asks for a plain-language flow walkthrough.
---

# Write a flow walkthrough

Produce a markdown walkthrough a non-engineer can follow, while still naming
the real nodes and settings. This doc is the usual content source before
`build-a-multipage-lucid`.

Never put PHI, SIP telephone numbers, transcripts, tokens, or secret values in
the walkthrough — not even as examples. Use synthetic clinic and caller
details only.

## Steps

1. **Scope.** Confirm which intent or path (for example schedule) and how deep
   to go (happy path only, or every branch and transfer). Soft-ask whether the
   result should live under `docs/`.

2. **Ground in the code.** Read `agents/<agent>/graph_builder.py` and the matching
   modules under `agents/<agent>/sub_agents/` (and their prompts and tools). Derive
   phases from the real route map; do not invent steps. Point at the file that
   holds a list instead of copying the list into the walkthrough when the list
   is long.

3. **Write for a layperson.** Short sentences. Plain titles for each step, then
   a short explanation, then the code name in a secondary line or backticks.
   Cover: what the caller hears, what the system checks or books, decisions,
   loops, and every early exit to a person.

4. **Cross-check.** Walk the draft against the code a second time. Prefer the
   code when a product doc disagrees. Keep a **"Mismatches"** section that
   names each disagreement (walkthrough or product doc versus code) and which
   one the walkthrough follows.

5. **Place the file.** Default for scheduling:
   `docs/scheduling-walkthrough.md`. For other flows, pick a clear name under
   `docs/` and link it from `docs/README.md` when the doc is meant to stay.
   Follow `docs/technical/documentation.md` for how project docs are organized.

6. **Stop for review** before turning the walkthrough into Lucid pages. The
   diagram skills assume an approved walkthrough (or an explicit waiver).

## Shape of a good walkthrough

- Opening: what this path is for, and what it is not.
- Phased sections in call order (entry, identity, capture, availability,
  booking, wrap-up, transfers).
- A section that lists every early exit to a person.
- A mismatches section.
- No pasted secrets, real telephone numbers, or real patient data.

An example of the form (scheduling) is `docs/scheduling-walkthrough.md`.

## Before you call it done

- A human can follow the call without reading the code.
- Every named node or setting exists in `agents/<agent>/` (spot-check against
  `agents/<agent>/graph_builder.py`).
- The mismatches section is present and honest.
- No PHI, SIP telephone numbers, transcripts, or secrets.
- `tests/unit/test_skills.py` still passes when this skill or its index rows
  change.
