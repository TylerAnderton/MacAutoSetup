---
name: release-ticket
description: >-
  Drafts an IntelePeer-shaped release ticket markdown for a staging → main
  promotion. Use when promote-a-branch runs a production promotion, or when
  the user asks for a release ticket draft.
---

# Release ticket

Produce a markdown file whose body matches the IntelePeer release-ticket
structure used for NGA graph promotions. Invoke this skill on every
`staging` → `main` promotion from `promote-a-branch`, and whenever the user
asks for a release draft.

Do not invent PHI, real production telephone numbers, or secret values.
Leave unknown sign-off fields as `FILL IN`.

Section markers (also in `scripts/workflow_catalog.py` as
`RELEASE_TICKET_SECTION_MARKERS`) must appear in this order with these exact
headings:

```text
== RELEASE NOTES ==
== RELEASE REGISTRY ==
== PAYLOAD (what changed) ==
== TESTING ==
== PRODUCTION NUMBERS ==
== ROLLBACK PLAN ==
== POST-PROD NOTES ==
```

## When to run

1. **Mandatory** during `promote-a-branch` when source is `staging` and target
   is `main` (after commit inventory; before or with the promotion MR
   description work).
2. **On request** when the user wants a release ticket draft for a promotion
   already in flight or already merged.

## Inputs

Gather from the promotion context and the consumer annex (do not hard-code
product names into this skill):

- Commit inventory moving onto `main` (titles and ticket keys).
- Promotion MR URL once it exists.
- List Management / policy notes when the promotion touches policies.
- Release version string, date, type, client/solution label, and released-by
  when the user or annex supplies them; otherwise `FILL IN`.

## Steps

1. **Ask where to save** the markdown file. Prefer the customer's Obsidian
   `Releases/` folder when the user has one. Do not commit release notes that
   contain PHI or real prod TNs into this workflow module. A consumer may keep
   sanitized release notes under its own docs if the user chooses that path.
2. **Draft the body** using the section templates below, in order.
3. **Fill what is known** from the inventory and annex; keep sign-offs and
   unknown fields as `FILL IN`.
4. **Show the path** to the user and offer to adjust before they paste into
   Jira or Confluence.

## Section templates

Copy this skeleton and replace placeholders. Keep field labels and spacing
style; use `N/A` when a payload line does not apply.

```text
== RELEASE NOTES ==
* <bullet: caller- or engineer-visible change; cite ticket key when known>
* <bullet: pin / shared-graph notes when relevant>

== RELEASE REGISTRY ==
Release Version:    <product-or-agent-release-id>
Release Date:         <YYYY-MM-DD>
Release Type:        <Major|Minor|Patch>
Client/Solution:      <client and solution label>
Released By:          <name or FILL IN>

== PAYLOAD (what changed) ==
SmartFlows: N/A
List Management: <what changed in LM / policies/<env>/, or N/A>
LangGraph Agent MR:  <promotion or feature MR URL>
Current Policies: <LM list name> (<list_id>), and attached to Dev Story: <KEY or N/A>

API Wrappers:        N/A
Scheduled Jobs:     N/A
Database Changes:    N/A
.env Changes:         <Key Vault / env notes, or N/A>

== TESTING ==
Data Sign-off:       FILL IN
QA Sign-off:          FILL IN

UAT Sign-off:        FILL IN

== PRODUCTION NUMBERS ==
<Either:>
Unchanged from <prior-release-id> (see that release).
<Or a markdown table with columns:>
| Main Dial In Number | Office/Department Name | Aqurio Number |
|---|---|---|
| <synthetic or annex TN> | <office> | <Aqurio TN> |

Never invent real customer TNs; prefer "Unchanged from …" or annex inventory
the user supplies.

== ROLLBACK PLAN ==
1. Redeploy Function App from prior `main` tip (<prior version / MR>).
2. Revert List Management uploads for <what this release changed>, if any.
3. Confirm `GET /api/health` and spot-check dial-in routing when numbers moved.

== POST-PROD NOTES ==
FILL IN
```

## Before you call it done

- File exists at the path the user chose.
- All seven section markers are present in order with the field labels above.
- No PHI, secrets, or invented production TNs were written.
- `promote-a-branch` for `staging` → `main` invoked this skill (or the user
  waived it explicitly).
