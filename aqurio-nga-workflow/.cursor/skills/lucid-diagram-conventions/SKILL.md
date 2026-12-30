---
name: lucid-diagram-conventions
description: >-
  Shared look and structure for every Lucid flowchart in this project: page
  order, colors, node text, sizes, grid, elbow connectors, legend, and side
  notes. Use when creating or editing any Lucid diagram, flowchart, or
  Lucidchart page, or when the user asks for a Lucid visualization of a flow.
---

# Lucid diagram conventions

Every Lucid flowchart in this repo follows these conventions. Load this skill
before building or changing a Lucid diagram. Multi-page work also follows
`build-a-multipage-lucid`.

Never put PHI, SIP telephone numbers, transcripts, tokens, or secret values in
a diagram, side note, or example.

## Page structure

1. **Overview first.** Plain labels only (no code line). Smaller boxes are fine.
2. **Detail pages next.** Plain title plus a short sub-line, plus a small gray
   code name (the node or setting in the code).
3. **Green page markers.** "From page N: …" at the start of a detail page and
   "Ready: on to page N+1" at the end connect the pages.
4. **Transfers or exits last.** Put hand-offs and early exits on their own
   page when the flow has several of them.

Cross-check every code name against `agents/<agent>/graph_builder.py` (and the
matching files under `agents/<agent>/`). Prefer the code when a walkthrough and
the code disagree; call the mismatch out in a side note.

## Colors (fill / stroke)

| Meaning | Fill | Stroke |
|---|---|---|
| Agent talks with the caller | `#DCEBFF` | `#2F6FDB` |
| System step (checks or books) | `#EADCFB` | `#7A3FC9` |
| Decision | `#FFF3C4` | `#C99700` |
| Start, or continue on another page | `#D8F3DC` | `#2E8B57` |
| Hand off to a person | `#FFD9D6` | `#D64545` |

Text color is `#1F2937`. Normal lines are `#4B5563` at width 2. Transfer exits
use a dashed red stroke (`#D64545`).

## Node text

- Title: 18px bold, at most about 40 characters, layperson wording.
- Sub-line: 15px, at most about 55 characters.
- Code line (detail pages only): 13px Courier New, color `#4B5563`.

Overview pages omit the code line.

## Sizes and grid

| Kind | Size |
|---|---|
| Process | 400 × 140 |
| Decision | 420 × 220 |
| Terminator | 420 × 160 |
| Tall fan-in box | 400 × 1200 (rare; many inputs on one edge) |
| Overview process / terminator | about 340 × 110 |

- Column centers at 300, 900, 1500, 2100, 2700, 3300 (600 px pitch).
- At least 60 px clearance between shapes.
- Row pitch at least about 270–310 px.
- Page title: 28px at (100, 0). Phase headers: 22px.

## Lines and labels

- Elbow connectors with both ends pinned to a shape edge.
- Label every decision branch (16px, side "top").
- Same-side U-shaped elbows for loop-backs (for example RIGHT to RIGHT).
- A tall box can take many inputs by pinning endpoints to fractions of its
  edge so the fan-in lines stay horizontal.

## Legend and side note

- Five 400 × 56 legend rectangles at x=3400, spaced 116 px apart, in the color
  order blue, purple, yellow, green, red.
- Side note below the legend at about y=640, width 400. First line:

  > Small gray text under each title is the node or setting name in the code.

- Use the rest of the note for simplifications and any doc-versus-code
  mismatches the page deliberately follows.

## Import settings

- Product: Lucidchart.
- Assisted layout off (pin coordinates yourself).
- Shape and line ids must be unique across the whole document. Prefix each
  detail page (page 1 none, then b_, c_, and so on).

The page builder at
`.cursor/skills/build-a-multipage-lucid/scripts/lucid_page.py` encodes these
sizes, colors, and checks.

## Before you call it done

- Every page was exported as a PNG and checked for overlaps and bad label
  placement (elbow geometry is not preflight-checked).
- Clearance and duplicate-id checks from the page builder are clean (legend
  swatches may sit closer than 60 px; that is accepted).
- Side notes name every simplification and every known mismatch with the code
  or with `docs/technical/documentation.md` / a walkthrough under `docs/`.
- `tests/unit/test_skills.py` still passes when this skill or its index rows
  change.
