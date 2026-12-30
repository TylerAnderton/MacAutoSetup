"""Honesty checks for docs/skills paths and wording this initiative adds.

Path existence and a few non-brittle phrase checks. Does not assert on agent
prompt or tool-description string contents.
"""

from __future__ import annotations

from pathlib import Path

from workflow_catalog import (
    CODE_REVIEW_PATH,
    CONSOLE_PROD_URL,
    CONSOLE_QA_URL,
    CONSUMER_ANNEX_PATH,
    CONSUMER_ANNEX_SCHEMA_PATH,
    CONSUMER_AQURIO_SDK_PATH,
    DECISION_MODEL_CONFLUENCE_FRAGMENT,
    DEPLOYMENT_PATH,
    DESIGN_RULES_PATH,
    DOCUMENTATION_PATH,
    GIT_WORKFLOW_PATH,
    GIT_WORKFLOW_RULE,
    GO_LIVE_CHECKLIST_PATH,
    GO_LIVE_CONFLUENCE_FRAGMENT,
    INVARIANTS_PATH,
    NON_TECHNICAL_DOCS,
    OPERATOR_CONSOLE_PATH,
    POLICY_MAINTENANCE_PATH,
    PROMOTE_SKILL,
    RELEASE_TICKET_SKILL,
    REVIEW_REPORT_DIR,
    ROOT_PROCESS_DOCS,
    SEED_TEST_SUITES_SKILL,
    SESSION_HISTORY_PATH,
    TECHNICAL_DOCS,
    VERSION_PATH,
    WORKFLOW_VERSION,
)

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".cursor" / "skills"
DOCS = ROOT / "docs"


def _read(rel: str) -> str:
    path = ROOT / rel
    assert path.is_file(), f"missing {rel}"
    return path.read_text(encoding="utf-8")


def test_promote_and_seed_skill_paths_exist() -> None:
    assert (SKILLS / PROMOTE_SKILL / "SKILL.md").is_file()
    assert (SKILLS / SEED_TEST_SUITES_SKILL / "SKILL.md").is_file()


def test_fetch_session_transcripts_uses_history_endpoint_only() -> None:
    text = _read(".cursor/skills/fetch-session-transcripts/SKILL.md")
    assert SESSION_HISTORY_PATH in text
    assert "customer_id" in text
    # Non-history single-session GET must not remain as the fetch path.
    assert "/api/session/{session_id}?customer_id=" not in text
    assert "No history" not in text
    assert "only the single-session GET" not in text


def test_process_docs_live_under_technical_or_non_technical() -> None:
    assert (DOCS / "technical").is_dir()
    assert (DOCS / "non-technical").is_dir()
    for rel in (
        DOCUMENTATION_PATH,
        DESIGN_RULES_PATH,
        GIT_WORKFLOW_PATH,
        DEPLOYMENT_PATH,
        INVARIANTS_PATH,
        CONSUMER_ANNEX_SCHEMA_PATH,
        OPERATOR_CONSOLE_PATH,
        CODE_REVIEW_PATH,
        POLICY_MAINTENANCE_PATH,
        GO_LIVE_CHECKLIST_PATH,
    ):
        assert (ROOT / rel).is_file(), f"missing {rel}"
    # Index only at docs root — no process SoT left flat.
    for name in ROOT_PROCESS_DOCS:
        assert not (DOCS / name).exists(), f"{name} must not remain at docs/ root"
    docs = _read(DOCUMENTATION_PATH)
    assert f"{TECHNICAL_DOCS}/" in docs
    assert f"{NON_TECHNICAL_DOCS}/" in docs
    assert "may remain at `docs/` root" not in docs
    for phrase in (
        "caller experience",
        "flow walkthrough",
        "Lucid",
    ):
        assert phrase.lower() in docs.lower(), f"documentation.md missing {phrase!r}"


def test_operator_console_and_go_live_pages() -> None:
    op_text = _read(OPERATOR_CONSOLE_PATH)
    assert "qa_" in op_text and "prod_" in op_text
    assert CONSOLE_QA_URL in op_text and CONSOLE_PROD_URL in op_text
    gl_text = _read(GO_LIVE_CHECKLIST_PATH)
    assert GO_LIVE_CONFLUENCE_FRAGMENT in gl_text or "Go-Live Checklist" in gl_text


def test_decision_model_guidance_and_confluence_link() -> None:
    design = _read(DESIGN_RULES_PATH)
    assert "TypeSafeCall" in design or "decision model" in design.lower()
    assert (
        DECISION_MODEL_CONFLUENCE_FRAGMENT in design
        or "Support for Decision Model" in design
    )


def test_code_review_guidance_outside_worktree_explicit_request_only() -> None:
    text = _read(CODE_REVIEW_PATH)
    assert REVIEW_REPORT_DIR in text
    assert "explicit" in text.lower()
    assert "/review" in text
    assert ".gitignore" not in text or (
        "no" in text.lower() and "gitignore" in text.lower()
    )
    # Must not teach personal note-copy workflows.
    assert "obsidian" not in text.lower()
    assert "note-vault" not in text.lower()
    assert "personal note" not in text.lower()


def test_git_workflow_has_mr_template_and_promotion() -> None:
    text = _read(GIT_WORKFLOW_PATH)
    for heading in (
        "Summary",
        "Scope",
        "Behavior",
        "Verification",
        "Tickets",
        "Risks",
        "Docs",
    ):
        assert heading in text, (
            f"git-workflow.md missing MR template section {heading!r}"
        )
    assert PROMOTE_SKILL in text
    assert "Smiledoctors" not in text or "template" in text.lower()


def test_policy_maintenance_doc_exists_and_is_cited() -> None:
    assert (ROOT / POLICY_MAINTENANCE_PATH).is_file()
    csv_skill = _read(".cursor/skills/generate-policies-csv/SKILL.md")
    assert "policy-maintenance" in csv_skill
    assert "location" in csv_skill.lower() and "policy_key_loc" in csv_skill


def test_docs_readme_lists_promote_and_shared_pages() -> None:
    readme = _read("docs/README.md")
    assert PROMOTE_SKILL in readme or "Promote" in readme
    assert "operator" in readme.lower()
    assert "go-live" in readme.lower() or "go live" in readme.lower()
    assert TECHNICAL_DOCS in readme
    assert NON_TECHNICAL_DOCS in readme
    # Index links go through technical/ or non-technical/, not flat siblings.
    assert "](documentation.md)" not in readme
    assert "](git-workflow.md)" not in readme


def test_git_workflow_cite_rule_exists_and_stays_thin() -> None:
    """Thin rule must point at docs/technical/git-workflow.md without inlining it."""
    path = ROOT / ".cursor" / "rules" / GIT_WORKFLOW_RULE
    assert path.is_file(), f"missing .cursor/rules/{GIT_WORKFLOW_RULE}"
    text = path.read_text(encoding="utf-8")
    assert GIT_WORKFLOW_PATH in text
    assert "docs/git-workflow.md" not in text.replace(GIT_WORKFLOW_PATH, "")
    # Stay thin: do not paste the full branching table into the rule.
    assert len(text) < 2500
    assert "feature/" not in text or "open and follow" in text.lower()


def test_skills_and_guides_cite_classified_doc_paths() -> None:
    """No flat consumer/process path leftovers in skills, rules, agents, guides."""
    banned_flat = (
        "docs/git-workflow.md",
        "docs/documentation.md",
        "docs/design-rules.md",
        "docs/deployment.md",
        "docs/INVARIANTS.md",
        "docs/consumer-annex-schema.md",
        "docs/workflow-annex.md",
        "docs/agent-flow.md",
        "docs/caller-experience.md",
        "docs/aqurio-sdk.md",
        "docs/mermaid/",
        "docs/adr/",
    )
    classified_prefixes = (
        f"{TECHNICAL_DOCS}/",
        f"{NON_TECHNICAL_DOCS}/",
        "workflow/docs/technical/",
        "workflow/docs/non-technical/",
    )
    roots = [
        ROOT / ".cursor" / "skills",
        ROOT / ".cursor" / "rules",
        ROOT / ".cursor" / "commands",
        ROOT / ".cursor" / "agents",
        ROOT / "AGENTS.md",
        ROOT / "README.md",
        ROOT / "CONSUMER.md",
    ]
    files: list[Path] = []
    for root in roots:
        if root.is_file():
            files.append(root)
        elif root.is_dir():
            files.extend(root.rglob("*"))
    offenders: list[str] = []
    for path in files:
        if not path.is_file():
            continue
        if path.suffix not in {".md", ".mdc"}:
            continue
        text = path.read_text(encoding="utf-8")
        scrubbed = text
        for prefix in classified_prefixes:
            while prefix in scrubbed:
                start = scrubbed.index(prefix)
                end = start + len(prefix)
                while end < len(scrubbed) and scrubbed[end] not in " \n\t`)'\"|,":
                    end += 1
                scrubbed = scrubbed[:start] + scrubbed[end:]
        for banned in banned_flat:
            if banned in scrubbed:
                offenders.append(f"{path.relative_to(ROOT)}:{banned}")
    assert not offenders, "flat docs path citations remain:\n" + "\n".join(offenders)


def test_annex_schema_recommends_technical_paths() -> None:
    schema = _read(CONSUMER_ANNEX_SCHEMA_PATH)
    assert CONSUMER_ANNEX_PATH in schema
    assert CONSUMER_AQURIO_SDK_PATH in schema


# --- v0.0.3 structural honesty (paths / pins only; no skill or doc phrase probes) ---


def test_workflow_version_file_matches_catalog() -> None:
    path = ROOT / VERSION_PATH
    assert path.is_file(), f"missing {VERSION_PATH}"
    assert path.read_text(encoding="utf-8").strip() == WORKFLOW_VERSION


def test_release_ticket_skill_path_exists() -> None:
    assert (SKILLS / RELEASE_TICKET_SKILL / "SKILL.md").is_file(), (
        f"missing skill {RELEASE_TICKET_SKILL}"
    )
