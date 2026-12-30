# Go-live checklist

Production cutovers for LangGraph voice agents follow the shared IntelePeer
checklist. Use it as the source of truth for stakeholder sign-off and operator
steps.

**Primary checklist (Confluence):**
[DRAFT - Production Deployment Go-Live Checklist (LangGraph LiveKit)](https://advantone.atlassian.net/wiki/spaces/IVR/pages/4975165474/DRAFT+-+Production+Deployment+Go-Live+Checklist+LangGraph+LiveKit)

## Shared notes

- Promote and deploy on the **`staging` → `main`** line per
  [`git-workflow.md`](../technical/git-workflow.md) and the `promote-a-branch` skill
  before treating production as authoritative.
- Policy JSON in git must match List Management before go-live; see
  [`policy-maintenance.md`](../technical/policy-maintenance.md).
- Console TN groups, prod numbers, and LiveKit attach steps are coordinated with
  [`deployment.md`](../technical/deployment.md) and the operator console guide
  [`operator-console.md`](../technical/operator-console.md).

Engineers: keep the Confluence page current when process changes; this file only
links and anchors workflow docs.