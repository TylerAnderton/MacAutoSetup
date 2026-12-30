---
name: build-a-multipage-lucid
description: >-
  Builds a multi-page Lucid flowchart one page at a time from a walkthrough or
  the graph: scratch page, PNG review, then a full-document recreate per added
  page. Use when turning a flow walkthrough into Lucid pages, adding a page to
  an existing Lucid flow doc, or recreating a multi-page Lucidchart diagram.
---

# Build a multi-page Lucid diagram

Follow `lucid-diagram-conventions` for look and structure. This skill is the
process: one page at a time, scratch then final, through the Lucid MCP.

Never put PHI, SIP telephone numbers, transcripts, tokens, or secret values in
a diagram or example.

## Decide the shape

1. Prefer **one document with several pages** when the pages are phases of the
   same flow (overview, then detail, transfers last).
2. Prefer **separate documents** only when the flows are independent.
3. Source material: a walkthrough under `docs/` (for scheduling, see
   `docs/scheduling-walkthrough.md`) cross-checked against
   `agents/<agent>/graph_builder.py` and the matching files under `agents/<agent>/`.
   Prefer the code when they disagree; note the mismatch on the page.

## Per page

1. Build the page JSON with
   `.cursor/skills/build-a-multipage-lucid/scripts/lucid_page.py`
   (node, line, text, legend, side note, clearance and duplicate-id checks).
2. Create a **scratch** single-page Lucidchart document via the Lucid MCP with
   assisted layout off. Do not update an existing doc — the import creates a
   new document each time.
3. Export that page as a PNG through the Lucid MCP and review it (overlaps,
   label placement, elbow paths). Elbow geometry is not preflight-checked.
4. Summarize the page for the user: what it covers, simplifications, and any
   doc-versus-code mismatches. **Only embed an image that was actually saved
   to disk**; otherwise link the Lucid document.
5. Stop for human approval before the next page. Never treat silence as
   approval.

## Final document

The Lucid import cannot patch an existing document. Each added page means
**recreating** the whole document with every page's JSON:

1. Prefix ids on detail pages so they stay unique document-wide (page 1 none,
   then b_, c_, and so on) via the page builder's prefix helper.
2. Assemble `version: 1` with a pages array and create a new Lucidchart doc
   with assisted layout off.
3. Export every page as a PNG and spot-check.
4. Rename prior scratch and superseded docs to a title that ends with
   "(superseded, safe to delete)". The Lucid API cannot delete documents —
   tell the user to delete them by hand.
5. Report the final document URL.

## Large JSON

Shell and chat truncation can corrupt a large payload. When the combined JSON
is large:

1. Read the file in chunks of at most about 19,000 characters and join them
   exactly at the boundaries (no overlap, no missing characters).
2. After create, compare the submitted JSON byte count from the Lucid MCP
   response with the local file size. They must match.
3. Pass the specification inline, as the full JSON text in the create call's
   specification argument. The Lucid MCP has no file-path or file-reference form
   (`@path`, `$file`, and similar do not work). Inline is how every earlier
   page and the 120 KB scheduling document were created; do not look for
   another way.
4. Keep a ready-to-paste copy on disk (compact JSON, one line, split into
   parts of about 16,000 characters) and print the parts with the shell so
   the exact text is in context before the create call.

## Guardrails (never skip)

The parent agent makes every Lucid create, update, and export call itself.

- **Do not delegate Lucid calls to a subagent.** A subagent has no history of
  how earlier pages were made, so it improvises. One did, when a 64 KB create
  felt awkward: it hunted for Lucid tokens in Cursor's database, Chrome
  cookies, and the keychain.
- **Lucid is already signed in.** If a Lucid tool call errors, report the
  error and stop. Never run the MCP sign-in tool unless the tool result says
  authentication is needed, and never search for credentials.
- **Never read or decrypt credential stores**: browser cookies, the OS
  keychain or "Safe Storage" entries, Cursor's internal state database, MCP token
  caches, environment files, or any `*token*` file. This applies to
  subagents too, including when you hand one a task.
- **A rejected or aborted tool call is not a cue to find a workaround.**
  Retry once if the cause is obvious (for example a truncated payload), then
  stop and tell the user what blocked you.
- **Only write scratch files under `/tmp/lucid/`.** Do not create temp
  copies of the payload inside the repo. If any ended up there, delete them
  before finishing and confirm `git status` shows nothing new from the run.
- **No build-process notes in the diagram.** Text such as "combine pages
  next" or "scratch" belongs in chat, not on a page. Final-page end markers
  should read as part of the flow.

## Reporting rules

- Summarize what is on the page in a few sentences.
- List simplifications (omitted branches, collapsed retries).
- Flag every known mismatch between the walkthrough and the code.
- Do not invent image paths. Embed only files that were written this turn.

## Before you call it done

- Every page was approved by a human after a PNG review.
- The final doc includes every approved page; ids are unique document-wide.
- Superseded docs were renamed; the user was told they must delete them.
- No credential lookups, no subagent Lucid calls, and no temp payload files in
  the repo (see Guardrails).
- No leftover build-process text on any page.
- Clearance and duplicate-id checks from the page builder are clean on the
  combined document.
- `tests/unit/test_skills.py` still passes when this skill or its index rows
  change.
