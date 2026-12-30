---
name: sync-docs-to-confluence
description: >-
  Publishes or updates Confluence pages from this repo's docs markdown and
  Mermaid charts via the Atlassian MCP. Use when the user asks to sync, when
  promote-a-branch requires sync before a staging/main merge, or whenever a
  sync is appropriate during feature work.
---

# Sync docs to Confluence

Atlassian MCP only. Raw GitLab markdown does not become a Confluence page by
itself — create or update pages through the MCP and convert the body into a
format Confluence accepts.

## Folders

Read Confluence folder IDs and space URLs from the consumer workflow annex
(`docs/technical/workflow-annex.md` or the path named in `CONSUMER.md`). Do not hard-code
customer folder URLs in this skill.

| Content | Annex heading |
|---|---|
| Centralized / shared agent docs | Confluence — shared docs folder |
| Customer overlay docs | Confluence — overlay docs folder |
| Named customer tree (optional) | Confluence — customer example folder |

## Steps

Required caller before merging promotions onto `staging` or `main`:
`promote-a-branch`. Outside promotion, callers are an explicit user request or
the agent when a sync is appropriate.

1. List the `docs/` markdown and `docs/non-technical/mermaid/` files that changed (or that
   the user named). Prefer Mermaid (and Lucid where already used).
2. For each page, find an existing Confluence page under the right folder by
   title. Update it when found; create under that folder when missing.
3. Convert prose into the MCP body format (markdown or storage as the tool
   accepts). Keep links to sibling docs working where Confluence allows.
4. Mermaid: fenced Mermaid in markdown usually will not render as a diagram
   in Confluence. Insert the site's Mermaid macro (or equivalent) with the
   diagram source from the `.md` file.
5. Do not put PHI, SIP telephone numbers, transcripts, or secrets into
   Confluence.
6. Report which pages were created vs updated and their URLs.

## Before you call it done

- Every intended doc has a Confluence page under the correct folder.
- Mermaid pages use macros (or the user accepted a text-only fallback).
- No secrets or PHI were pasted into page bodies.
