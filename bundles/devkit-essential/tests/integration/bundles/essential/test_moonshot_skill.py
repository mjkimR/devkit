"""The optional moonshot competition coexists with the same-named designer."""

from __future__ import annotations

from pathlib import Path

import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

BUNDLES = Path(__file__).resolve().parents[4] / "src/devkit_essential/bundles"
MOONSHOT = BUNDLES / "moonshot/bundle"
SKILL = MOONSHOT / "skills/moonshot/SKILL.md"


def test_only_the_opt_in_core_preset_projects_the_user_only_skill_beside_the_designer(tmp_path: Path) -> None:
    essential = load_bundle(BUNDLES / "essential/bundle")
    moonshot = load_bundle(MOONSHOT)
    assert moonshot.auto_select is False
    assert moonshot.default_preset == "core"
    assert set(moonshot.presets["core"]) == {"moonshot"}
    (skill,) = moonshot.assets
    assert (skill.id, skill.kind, skill.invocation) == ("moonshot", "skill", "user")
    assert skill.context_prerequisite is False

    update_config(tmp_path, presets={"moonshot": ["core"]}, agents=["claude-code", "codex", "antigravity"])
    sync_project(tmp_path, [InstalledBundle("devkit-essential", essential.version, b) for b in (essential, moonshot)])
    assert (tmp_path / ".claude/agents/moonshot.md").is_file()
    assert (tmp_path / ".codex/agents/moonshot.toml").is_file()
    assert not (tmp_path / ".agents/agents/moonshot.md").exists()

    claude = tmp_path / ".claude/skills/moonshot"
    shared = tmp_path / ".agents/skills/moonshot"
    _, head, body = (claude / "SKILL.md").read_text().split("---\n", 2)
    assert yaml.safe_load(head)["disable-model-invocation"] is True
    assert body == SKILL.read_text().split("---\n", 2)[2]
    assert (shared / "SKILL.md").read_bytes() == SKILL.read_bytes()
    assert yaml.safe_load((shared / "agents/openai.yaml").read_text())["policy"]["allow_implicit_invocation"] is False
    for root in (claude, shared):
        assert (root / "references/core.md").read_bytes() == (BUNDLES / "essential/bundle/moonshot.md").read_bytes()
    assert "moonshot" not in (tmp_path / "AGENTS.md").read_text()


def test_the_explicit_competition_protects_a_probe_and_independent_scoring() -> None:
    text = SKILL.read_text()
    assert_rule(text, "run only when the user explicitly invokes", "no argument", "current task")
    assert_rule(text, "on every run read", "(references/core.md)")
    assert_rule(text, "two independent orthodox attempts", "one moonshot in parallel", "up to two rounds")
    assert_rule(text, "two independent moonshot designers", "one probe per designer", "up to three rounds")
    assert_rule(text, "missing role", "without substitution", "without claiming a comparison or winner")
    assert_rule(text, "separate `scout` or `implementer`", "before declaring an orthodox win")
    assert_rule(text, "independently rerun", "same rubric", "any combined candidate")
    assert_rule(text, "apply only an independently verified winner", "when authorized", "rerun the locked check")
