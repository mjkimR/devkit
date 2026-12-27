"""The opt-in moonshot skill and its independent designer can be installed together."""

from __future__ import annotations

from pathlib import Path

import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_essential/bundles/essential/bundle"
SKILL = BUNDLE / "skills/moonshot/SKILL.md"


def test_all_projects_the_user_only_skill_beside_orchestrate_and_the_designer(tmp_path: Path) -> None:
    essential = load_bundle(BUNDLE)
    update_config(tmp_path, presets={"essential": ["all"]}, agents=["claude-code", "codex", "antigravity"])
    sync_project(tmp_path, [InstalledBundle("devkit-essential", essential.version, essential)])
    assert (tmp_path / ".claude/agents/moonshot-designer.md").is_file()
    assert (tmp_path / ".codex/agents/moonshot-designer.toml").is_file()
    assert not (tmp_path / ".agents/agents/moonshot-designer.md").exists()

    claude = tmp_path / ".claude/skills/moonshot"
    shared = tmp_path / ".agents/skills/moonshot"
    _, head, body = (claude / "SKILL.md").read_text().split("---\n", 2)
    assert yaml.safe_load(head)["disable-model-invocation"] is True
    assert body == SKILL.read_text().split("---\n", 2)[2]
    assert (shared / "SKILL.md").read_bytes() == SKILL.read_bytes()
    assert yaml.safe_load((shared / "agents/openai.yaml").read_text())["policy"]["allow_implicit_invocation"] is False
    for root in (claude, shared):
        assert (root.parent / "orchestrate/SKILL.md").is_file()
        assert (root / "references/core.md").read_bytes() == (BUNDLE / "moonshot.md").read_bytes()
    assert "moonshot" not in (tmp_path / "AGENTS.md").read_text()


def test_the_explicit_competition_protects_a_probe_and_independent_scoring() -> None:
    text = SKILL.read_text()
    assert_rule(text, "run only when the user explicitly invokes", "no argument", "current task")
    assert_rule(text, "on every run read", "(references/core.md)")
    assert_rule(text, "two independent orthodox attempts", "one moonshot in parallel", "up to two rounds")
    assert_rule(text, "two independent moonshot designers", "one probe per designer", "up to three rounds")
    assert_rule(text, "missing role", "without substitution", "without claiming a comparison or winner")
    assert_rule(text, "`moonshot-designer`", "only the design brief", "even in later rounds")
    assert_rule(text, "separate `scout` or `implementer`", "before declaring an orthodox win")
    assert_rule(text, "independently rerun", "same rubric", "any combined candidate")
    assert_rule(text, "apply only an independently verified winner", "when authorized", "rerun the locked check")
