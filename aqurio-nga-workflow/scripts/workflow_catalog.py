"""Shared catalog constants for managed Cursor assets and process docs.

Skills, honesty tests, and docs cite these names and URLs so the strings are
not redefined only in tests.
"""

from __future__ import annotations

# Skills added by the docs/skills update initiative.
PROMOTE_SKILL = "promote-a-branch"
SEED_TEST_SUITES_SKILL = "seed-test-suites"
RELEASE_TICKET_SKILL = "release-ticket"
REQUIRED_NEW_SKILLS = frozenset(
    {PROMOTE_SKILL, SEED_TEST_SUITES_SKILL, RELEASE_TICKET_SKILL}
)

# Workflow module semver (root VERSION file must match).
WORKFLOW_VERSION = "0.0.3"
VERSION_PATH = "VERSION"

# Jira browse base for MR Tickets hyperlinks (WF-04).
JIRA_BROWSE_BASE_URL = "https://advantone.atlassian.net/browse/"

# IntelePeer release-ticket section markers (WF-07 / release-ticket skill).
RELEASE_NOTES_MARKER = "== RELEASE NOTES =="
RELEASE_REGISTRY_MARKER = "== RELEASE REGISTRY =="
RELEASE_PAYLOAD_MARKER = "== PAYLOAD"
RELEASE_TESTING_MARKER = "== TESTING =="
RELEASE_PRODUCTION_NUMBERS_MARKER = "== PRODUCTION NUMBERS =="
RELEASE_ROLLBACK_MARKER = "== ROLLBACK PLAN =="
RELEASE_POST_PROD_MARKER = "== POST-PROD NOTES =="
RELEASE_TICKET_SECTION_MARKERS = (
    RELEASE_NOTES_MARKER,
    RELEASE_REGISTRY_MARKER,
    RELEASE_PAYLOAD_MARKER,
    RELEASE_TESTING_MARKER,
    RELEASE_PRODUCTION_NUMBERS_MARKER,
    RELEASE_ROLLBACK_MARKER,
    RELEASE_POST_PROD_MARKER,
)

# Session ID → customer_id (WF-20). Synthetic example only; last 7 digits of
# the second hyphen-separated section.
SESSION_ID_CUSTOMER_ID_PARSE_HINT = "last 7 digits"
SESSION_ID_EXAMPLE = (
    "2468135790-000000000004567890-SR-000-000000000000XYZ111-AABBCCDD"
)
SESSION_ID_CUSTOMER_ID_EXAMPLE = "4567890"

# QA mock transfer destination (DOC-14); documented in policy-maintenance only.
QA_MOCK_TRANSFER_TN = "+19543808948"

# Annex headings added in v0.0.3 (DOC-01, DOC-11).
ANNEX_REQUIREMENTS_DIRECTORY_HEADING = "Requirements directory"
ANNEX_DEPLOYMENT_INVENTORY_HEADING = "Deployment inventory"

# Consumer ticket-scoped requirements tree (DOC-01).
CONSUMER_REQUIREMENTS_DIR = "docs/requirements"

# Confluence pages cited by deployment docs (DOC-12, DOC-13).
CORE_SCHEDULING_RELEASE_VERSIONS_URL = (
    "https://advantone.atlassian.net/wiki/spaces/AET/pages/4975525894/"
    "Core+Scheduling+Agent+Release+Versions"
)
NGA_LIVEKIT_URL = (
    "https://advantone.atlassian.net/wiki/spaces/DEVDOCS/pages/4969594892/"
    "NGA+LiveKit"
)

# Portable reviewer agents under .cursor/agents/ (filenames).
LANGGRAPH_REVIEWER = "langgraph-reviewer.md"
FASTAPI_HOST_REVIEWER = "fastapi-host-reviewer.md"
SECURITY_REVIEWER = "security-reviewer.md"
TEST_GAPS_REVIEWER = "test-gaps-reviewer.md"
DOMAIN_REVIEWER_TEMPLATE = "domain-reviewer.md"
REQUIRED_AGENTS = frozenset(
    {
        LANGGRAPH_REVIEWER,
        FASTAPI_HOST_REVIEWER,
        SECURITY_REVIEWER,
        TEST_GAPS_REVIEWER,
        DOMAIN_REVIEWER_TEMPLATE,
    }
)

# QA mgmt session history path (NGA_MGMT_BASE_URL + this + customer_id).
SESSION_HISTORY_PATH = "/api/session/{session_id}/history"

# a-stack /review report location (outside any git worktree).
REVIEW_REPORT_DIR = "~/.cursor/reviews/"

# Operator console URLs and Confluence fragments cited by shared pages.
CONSOLE_QA_URL = "https://console-qa.aqurio.com/"
CONSOLE_PROD_URL = "https://console-prod.aqurio.com/"
DECISION_MODEL_CONFLUENCE_FRAGMENT = "Support+for+Decision+Model"
GO_LIVE_CONFLUENCE_FRAGMENT = "DRAFT+-+Production+Deployment+Go-Live+Checklist"

# Doc folder layout (enforced for this module and recommended for consumers).
TECHNICAL_DOCS = "docs/technical"
NON_TECHNICAL_DOCS = "docs/non-technical"

# Process SoT pages shipped by this module (all under docs/technical/).
DOCUMENTATION_PATH = f"{TECHNICAL_DOCS}/documentation.md"
DESIGN_RULES_PATH = f"{TECHNICAL_DOCS}/design-rules.md"
GIT_WORKFLOW_PATH = f"{TECHNICAL_DOCS}/git-workflow.md"
DEPLOYMENT_PATH = f"{TECHNICAL_DOCS}/deployment.md"
INVARIANTS_PATH = f"{TECHNICAL_DOCS}/INVARIANTS.md"
CONSUMER_ANNEX_SCHEMA_PATH = f"{TECHNICAL_DOCS}/consumer-annex-schema.md"
OPERATOR_CONSOLE_PATH = f"{TECHNICAL_DOCS}/operator-console.md"
CODE_REVIEW_PATH = f"{TECHNICAL_DOCS}/code-review.md"
POLICY_MAINTENANCE_PATH = f"{TECHNICAL_DOCS}/policy-maintenance.md"
GO_LIVE_CHECKLIST_PATH = f"{NON_TECHNICAL_DOCS}/go-live-checklist.md"

# Recommended consumer instance paths (skills cite these; annex may override).
CONSUMER_ANNEX_PATH = f"{TECHNICAL_DOCS}/workflow-annex.md"
CONSUMER_AGENT_FLOW_PATH = f"{TECHNICAL_DOCS}/agent-flow.md"
CONSUMER_ADR_DIR = f"{TECHNICAL_DOCS}/adr"
CONSUMER_AQURIO_SDK_PATH = f"{TECHNICAL_DOCS}/aqurio-sdk.md"
CONSUMER_CALLER_EXPERIENCE_PATH = f"{NON_TECHNICAL_DOCS}/caller-experience.md"
CONSUMER_MERMAID_DIR = f"{NON_TECHNICAL_DOCS}/mermaid"

# Markdown process pages that must not remain at docs/ root (README is the index).
ROOT_PROCESS_DOCS = frozenset(
    {
        "documentation.md",
        "design-rules.md",
        "git-workflow.md",
        "deployment.md",
        "INVARIANTS.md",
        "consumer-annex-schema.md",
    }
)

# Thin always-on rule that points at docs/technical/git-workflow.md.
GIT_WORKFLOW_RULE = "git-workflow.mdc"
