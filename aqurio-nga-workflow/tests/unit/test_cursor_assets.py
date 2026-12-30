"""Cursor asset hygiene and link-script contract.

Fails when a skill/rule/command/agent is missing, misnamed, unmanifested, or
when the linker creates the wrong set of managed symlinks (including when a
stored symlink target is absolute instead of relative).
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
import yaml
from workflow_catalog import REQUIRED_AGENTS, REQUIRED_NEW_SKILLS

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".cursor" / "skills"
RULES = ROOT / ".cursor" / "rules"
COMMANDS = ROOT / ".cursor" / "commands"
AGENTS = ROOT / ".cursor" / "agents"
MANIFEST = ROOT / "MANIFEST.yml"
LINK_SCRIPT = ROOT / "scripts" / "link-cursor-assets.sh"


def _id(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{_id(path)} has no frontmatter"
    head, _, _ = text[4:].partition("\n---")
    data = yaml.safe_load(head)
    assert isinstance(data, dict), f"{_id(path)} frontmatter is not a mapping"
    return data


def _load_manifest() -> dict:
    assert MANIFEST.is_file(), f"missing manifest at {MANIFEST}"
    data = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(data, dict), "MANIFEST.yml must be a mapping"
    for key in ("skills", "rules", "commands", "agents"):
        assert key in data, f"MANIFEST.yml missing '{key}'"
        assert isinstance(data[key], list), f"MANIFEST.yml '{key}' must be a list"
    return data


def _skill_files() -> list[Path]:
    return sorted(SKILLS.glob("*/SKILL.md"))


def _rule_files() -> list[Path]:
    return sorted(RULES.glob("*.mdc"))


def _command_files() -> list[Path]:
    return sorted(COMMANDS.glob("*.md"))


def _agent_files() -> list[Path]:
    return sorted(AGENTS.glob("*.md"))


def test_there_are_skills_rules_commands_and_agents() -> None:
    assert _skill_files() and _rule_files() and _command_files() and _agent_files()


@pytest.mark.parametrize(
    "path",
    _skill_files() or [SKILLS / "_missing" / "SKILL.md"],
    ids=lambda p: p.parent.name if p.exists() else "no-skills",
)
def test_skill_frontmatter_names_its_folder_and_says_when(path: Path) -> None:
    assert path.is_file(), f"missing skill file at {path}"
    data = _frontmatter(path)
    assert data.get("name") == path.parent.name
    description = data.get("description")
    assert isinstance(description, str) and "Use when" in description, (
        f"{_id(path)}: the description must say 'Use when …'"
    )
    assert len(description) <= 1024


@pytest.mark.parametrize(
    "path",
    _rule_files() or [RULES / "_missing.mdc"],
    ids=lambda p: p.name if p.exists() else "no-rules",
)
def test_rule_frontmatter_has_a_description(path: Path) -> None:
    assert path.is_file(), f"missing rule file at {path}"
    data = _frontmatter(path)
    assert isinstance(data.get("description"), str) and data["description"].strip()


@pytest.mark.parametrize(
    "path",
    _agent_files() or [AGENTS / "_missing.md"],
    ids=lambda p: p.name if p.exists() else "no-agents",
)
def test_agent_frontmatter_names_its_file_stem(path: Path) -> None:
    assert path.is_file(), f"missing agent file at {path}"
    data = _frontmatter(path)
    assert data.get("name") == path.stem
    description = data.get("description")
    assert isinstance(description, str) and description.strip()


def test_every_manifest_path_exists() -> None:
    data = _load_manifest()
    missing: list[str] = []
    for name in data["skills"]:
        if not (SKILLS / name / "SKILL.md").is_file():
            missing.append(f"skills/{name}/SKILL.md")
    for name in data["rules"]:
        if not (RULES / name).is_file():
            missing.append(f"rules/{name}")
    for name in data["commands"]:
        if not (COMMANDS / name).is_file():
            missing.append(f"commands/{name}")
    for name in data["agents"]:
        if not (AGENTS / name).is_file():
            missing.append(f"agents/{name}")
    assert not missing, f"MANIFEST.yml lists paths that do not exist: {missing}"


def test_manifest_covers_every_cursor_asset_on_disk() -> None:
    data = _load_manifest()
    skill_dirs = {p.parent.name for p in _skill_files()}
    rule_names = {p.name for p in _rule_files()}
    command_names = {p.name for p in _command_files()}
    agent_names = {p.name for p in _agent_files()}
    assert set(data["skills"]) == skill_dirs
    assert set(data["rules"]) == rule_names
    assert set(data["commands"]) == command_names
    assert set(data["agents"]) == agent_names


def test_manifest_includes_required_new_skills_and_agents() -> None:
    data = _load_manifest()
    missing_skills = sorted(REQUIRED_NEW_SKILLS - set(data["skills"]))
    missing_agents = sorted(REQUIRED_AGENTS - set(data["agents"]))
    assert not missing_skills, f"MANIFEST.yml missing skills: {missing_skills}"
    assert not missing_agents, f"MANIFEST.yml missing agents: {missing_agents}"


def test_new_skills_and_agents_are_catalogued_in_agents_md() -> None:
    agents_md = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    for name in sorted(REQUIRED_NEW_SKILLS):
        assert f"`{name}`" in agents_md, f"{name} is not in AGENTS.md"
    for filename in sorted(REQUIRED_AGENTS):
        stem = Path(filename).stem
        assert f"`{stem}`" in agents_md, f"{stem} is not in AGENTS.md"


def _run_link(
    consumer: Path,
    *,
    workflow: Path | None = None,
    extra: list[str] | None = None,
) -> subprocess.CompletedProcess[str]:
    assert LINK_SCRIPT.is_file(), f"missing link script at {LINK_SCRIPT}"
    cmd = ["bash", str(LINK_SCRIPT), str(consumer)]
    if workflow is not None:
        cmd.append(str(workflow))
    if extra:
        cmd.extend(extra)
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def _managed_link_targets(manifest: dict, workflow: Path) -> dict[str, Path]:
    """Relative consumer path → absolute expected symlink target."""
    expected: dict[str, Path] = {}
    for name in manifest["skills"]:
        expected[f".cursor/skills/{name}"] = (
            workflow / ".cursor" / "skills" / name
        ).resolve()
    for name in manifest["rules"]:
        expected[f".cursor/rules/{name}"] = (
            workflow / ".cursor" / "rules" / name
        ).resolve()
    for name in manifest["commands"]:
        expected[f".cursor/commands/{name}"] = (
            workflow / ".cursor" / "commands" / name
        ).resolve()
    for name in manifest["agents"]:
        expected[f".cursor/agents/{name}"] = (
            workflow / ".cursor" / "agents" / name
        ).resolve()
    return expected


def _assert_relative_symlink(link: Path, want: Path) -> None:
    assert link.is_symlink(), f"{link} is not a symlink"
    stored = os.readlink(link)
    assert not os.path.isabs(stored), (
        f"{link} stores absolute target {stored!r}; want a relative path"
    )
    assert link.resolve() == want, f"{link} resolves to {link.resolve()}, want {want}"


def test_link_script_creates_relative_symlinks_for_every_manifest_entry(
    tmp_path: Path,
) -> None:
    manifest = _load_manifest()
    consumer = tmp_path / "consumer"
    consumer.mkdir()
    (consumer / ".cursor").mkdir()
    result = _run_link(consumer, workflow=ROOT)
    assert result.returncode == 0, result.stderr
    expected = _managed_link_targets(manifest, ROOT)
    for rel, target in expected.items():
        _assert_relative_symlink(consumer / rel, target)


def test_link_script_repairs_absolute_or_wrong_targets_to_relative(
    tmp_path: Path,
) -> None:
    manifest = _load_manifest()
    assert manifest["skills"], "need at least one skill to exercise repair"
    consumer = tmp_path / "consumer"
    skill_dir = consumer / ".cursor" / "skills"
    skill_dir.mkdir(parents=True)
    first = manifest["skills"][0]
    wrong = skill_dir / first
    # Absolute wrong target — must be replaced with a correct relative link.
    wrong.symlink_to((tmp_path / "nowhere").resolve())
    stale = skill_dir / "__stale_managed__"
    stale.symlink_to(ROOT / ".cursor" / "skills" / first)
    local_unmanaged = skill_dir / "local-engineer-skill"
    local_unmanaged.mkdir()
    (local_unmanaged / "SKILL.md").write_text("local\n", encoding="utf-8")

    result = _run_link(consumer, workflow=ROOT)
    assert result.returncode == 0, result.stderr
    repaired = skill_dir / first
    _assert_relative_symlink(repaired, (ROOT / ".cursor" / "skills" / first).resolve())
    assert local_unmanaged.is_dir() and not local_unmanaged.is_symlink()
    assert (local_unmanaged / "SKILL.md").read_text(encoding="utf-8") == "local\n"
    assert not stale.exists()


def test_link_script_repairs_correct_absolute_skill_to_relative(
    tmp_path: Path,
) -> None:
    """Even a correct absolute target must be rewritten as relative."""
    manifest = _load_manifest()
    assert manifest["skills"], "need at least one skill"
    consumer = tmp_path / "consumer"
    skill_dir = consumer / ".cursor" / "skills"
    skill_dir.mkdir(parents=True)
    first = manifest["skills"][0]
    absolute_ok = (ROOT / ".cursor" / "skills" / first).resolve()
    (skill_dir / first).symlink_to(absolute_ok)

    result = _run_link(consumer, workflow=ROOT)
    assert result.returncode == 0, result.stderr
    _assert_relative_symlink(skill_dir / first, absolute_ok)


def test_link_script_creates_relative_agent_symlinks(tmp_path: Path) -> None:
    manifest = _load_manifest()
    assert manifest["agents"], "need at least one agent to exercise agent links"
    consumer = tmp_path / "consumer"
    consumer.mkdir()
    (consumer / ".cursor").mkdir()
    result = _run_link(consumer, workflow=ROOT)
    assert result.returncode == 0, result.stderr
    first = manifest["agents"][0]
    _assert_relative_symlink(
        consumer / ".cursor" / "agents" / first,
        (ROOT / ".cursor" / "agents" / first).resolve(),
    )


def test_link_script_refuses_non_symlink_collision(tmp_path: Path) -> None:
    manifest = _load_manifest()
    assert manifest["rules"], "need at least one rule to exercise collision"
    consumer = tmp_path / "consumer"
    rules_dir = consumer / ".cursor" / "rules"
    rules_dir.mkdir(parents=True)
    first = manifest["rules"][0]
    collision = rules_dir / first
    collision.write_text("do not overwrite me\n", encoding="utf-8")

    result = _run_link(consumer, workflow=ROOT)
    assert result.returncode != 0
    assert collision.is_file() and not collision.is_symlink()
    assert collision.read_text(encoding="utf-8") == "do not overwrite me\n"


def test_link_script_host_mode_links_into_centralized_cursor(
    tmp_path: Path,
) -> None:
    """Host double-hop: host/.cursor/<managed> → centralized/.cursor/<managed>."""
    manifest = _load_manifest()
    host = tmp_path / "host"
    centralized_cursor = host / "centralized" / ".cursor"
    for kind, names in (
        ("skills", manifest["skills"]),
        ("rules", manifest["rules"]),
        ("commands", manifest["commands"]),
        ("agents", manifest["agents"]),
    ):
        for name in names:
            src = ROOT / ".cursor" / kind / name
            dest = centralized_cursor / kind / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Host-mode source links may themselves be relative.
            dest.symlink_to(os.path.relpath(src, dest.parent))

    result = _run_link(
        host,
        workflow=ROOT,
        extra=["--link-source", str(centralized_cursor)],
    )
    assert result.returncode == 0, result.stderr
    skill = manifest["skills"][0]
    link = host / ".cursor" / "skills" / skill
    _assert_relative_symlink(link, (centralized_cursor / "skills" / skill).resolve())
    agent = manifest["agents"][0]
    _assert_relative_symlink(
        host / ".cursor" / "agents" / agent,
        (centralized_cursor / "agents" / agent).resolve(),
    )
