---
name: fill-a-jira-ticket
description: >-
  Drafts and writes Jira tickets for NGA agent work via Atlassian MCP — interview,
  parent/sibling conventions, a markdown draft under the Cursor plans directory,
  human approval, then create or update. Use when filling an existing Jira
  description or creating new tickets. Does not require a note vault or a named
  review product.
---

# Fill a Jira ticket

Turns a settled request into one or more Jira tickets that match how nearby
tickets are already written. Site, cloud ID, and project keys come from the
Atlassian MCP connector — never hardcode them in this skill or in drafts.

Never put PHI, SIP telephone numbers, transcripts, tokens, or secret values in
a draft or example.

## Steps

1. **Interview.** Front-load clarity before drafting. Ask until settled:
   - which tickets to fill in or create;
   - for new tickets: project, type, and parent (when there is one);
   - goal, scope, acceptance criteria, and out of scope for each;
   - anything still unclear.

   Do not ask for a personal note-vault path.

2. **Learn conventions.** Fetch the parent and sibling tickets through the
   Atlassian MCP. Match their title style, section headings, labels and fields,
   branch notes, and markup. Prefer the MCP's content format guidance for the
   description body.

3. **Draft.** Write each ticket as its own markdown file in the Cursor plans
   directory under the home folder. Do not create or update Jira yet.

4. **Approval.** Stop for a human decision on each draft. Iterate until
   approved. Never treat silence or a timeout as approval. Do not prescribe a
   review product.

5. **Write.** After approval, create the new ticket or update the existing
   description through the Atlassian MCP. Report the ticket key and URL.

6. **Stop.** Commit only when the user asks.

If session IDs appear in the request, consider `fetch-session-transcripts`.

## Before you call it done

- Every draft was approved by a human.
- Every approved ticket was created or updated via Atlassian MCP.
- The engineer has the ticket key and URL for each write.
- `tests/unit/test_skills.py` still passes when this skill or its index rows
  change.
