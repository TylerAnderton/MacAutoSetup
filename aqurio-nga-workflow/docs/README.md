# Process docs index

Guides shipped by `aqurio-nga-workflow`. Instance page bodies (caller
experience, walkthroughs, KPI status, ADR bodies, consumer invariants, SDK
notes, overlay docs) stay in each LangGraph consumer.

## Technical (`docs/technical/`)

| Doc | Role |
|---|---|
| [technical/documentation.md](technical/documentation.md) | How docs are structured; technical vs non-technical folders |
| [technical/INVARIANTS.md](technical/INVARIANTS.md) | Never-violate rules for this workflow module |
| [technical/consumer-annex-schema.md](technical/consumer-annex-schema.md) | Required headings for `docs/technical/workflow-annex.md` |
| [technical/design-rules.md](technical/design-rules.md) | Universal engineering rules (incl. decision models) |
| [technical/git-workflow.md](technical/git-workflow.md) | Branches, commits, MRs, promotion, pins, worktrees |
| [technical/deployment.md](technical/deployment.md) | Shared deploy / policy path language |
| [technical/operator-console.md](technical/operator-console.md) | Operator console TN groups and live console links |
| [technical/code-review.md](technical/code-review.md) | a-stack `/review` enablement (explicit user request) |
| [technical/policy-maintenance.md](technical/policy-maintenance.md) | GitLab ↔ List Management policy sync |

## Non-technical (`docs/non-technical/`)

| Doc | Role |
|---|---|
| [non-technical/go-live-checklist.md](non-technical/go-live-checklist.md) | Go-live checklist pointer |

## Skills (selected)

| Skill | Use when |
|---|---|
| `promote-a-branch` | Promoting onto `staging` or `main` (docs + Confluence gates) |
| `release-ticket` | IntelePeer-shaped release ticket draft for staging → main |
| `seed-test-suites` | Session history → suite/fixture seeding before evaluate |
| `evaluate-cli-fixtures` | Judging CLI fixture runs |
| `fetch-session-transcripts` | Pulling QA session history JSON |

Full skills and portable reviewer agents catalog: root
[`AGENTS.md`](../AGENTS.md). Initialize / maintain:
[`README.md`](../README.md), [`CONSUMER.md`](../CONSUMER.md).
