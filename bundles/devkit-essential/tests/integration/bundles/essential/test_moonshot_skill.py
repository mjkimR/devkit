"""The opt-in moonshot skill and its independent designer can be installed together."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_essential/bundles/essential/bundle"
SKILL = BUNDLE / "skills/kit-moonshot/SKILL.md"


def test_all_projects_the_user_only_skill_beside_orchestrate_and_the_designer(tmp_path: Path) -> None:
    essential = load_bundle(BUNDLE)
    update_config(tmp_path, presets={"essential": ["all"]}, agents=["claude-code", "codex", "antigravity"])
    sync_project(tmp_path, [InstalledBundle("devkit-essential", essential.version, essential)])
    assert (tmp_path / ".claude/agents/moonshot-designer.md").is_file()
    assert (tmp_path / ".codex/agents/moonshot-designer.toml").is_file()
    assert not (tmp_path / ".agents/agents/moonshot-designer.md").exists()

    claude = tmp_path / ".claude/skills/kit-moonshot"
    shared = tmp_path / ".agents/skills/kit-moonshot"
    _, head, body = (claude / "SKILL.md").read_text().split("---\n", 2)
    assert yaml.safe_load(head)["disable-model-invocation"] is True
    assert body == SKILL.read_text().split("---\n", 2)[2]
    assert (shared / "SKILL.md").read_bytes() == SKILL.read_bytes()
    assert yaml.safe_load((shared / "agents/openai.yaml").read_text())["policy"]["allow_implicit_invocation"] is False
    for root in (claude, shared):
        assert (root.parent / "kit-orchestrate/SKILL.md").is_file()
        assert (root / "references/core.md").read_bytes() == (BUNDLE / "moonshot.md").read_bytes()
    assert "kit-moonshot" not in (tmp_path / "AGENTS.md").read_text()


@pytest.mark.contract("CAP-DIST-essential-bundle#moonshot-skill")
def test_the_coordinator_uses_the_stance_without_yielding_the_competition() -> None:
    text = SKILL.read_text()
    assert_rule(text, "on every run read", "(orchestration.md)", "(references/core.md)")
    assert_rule(text, "Moonshot takes precedence", "briefs", "resource allocation", "probes", "scoring", "stopping")
    assert_rule(text, "one competition", "one coordinator", "/kit-orchestrate", "independent scoring")
    assert_rule(
        text, "only the design brief", "eliminate the task", "replace any unbound method", "withhold the baseline"
    )


def test_the_explicit_competition_protects_a_probe_and_independent_scoring() -> None:
    text = SKILL.read_text()
    assert_rule(text, "run only when the user explicitly invokes", "no argument", "current task")
    assert_rule(
        text, "two independent orthodox attempts", "one moonshot in parallel", "up to two rounds", "four assignments"
    )
    assert_rule(
        text, "two independent moonshot designers", "one probe per designer", "six assignments", "up to three rounds"
    )
    assert_rule(text, "strongest reasoning", "queue excess work", "without cutting attempts or probes", "first batch")
    assert_rule(text, "total budget", "protecting a probe per designer", "independent scoring")
    assert_rule(text, "missing role", "without substitution", "without claiming a comparison or winner")
    assert_rule(text, "`moonshot-designer`", "only the design brief", "even in later rounds")
    assert_rule(text, "separate `scout` or `implementer`", "before declaring an orthodox win")
    assert_rule(text, "independently rerun", "same rubric", "any combined candidate")
    assert_rule(text, "apply only an independently verified winner", "when authorized", "rerun the locked check")


def test_user_sizing_replaces_presets_and_budgets_each_designer_experiment() -> None:
    text = SKILL.read_text()
    assert_rule(text, "replace each default", "unspecified settings", "without imposing preset caps")
    assert_rule(text, "one assignment per orthodox attempt", "two per designer", "separate probe")
    assert_rule(text, "three orthodox attempts", "five designers", "up to five rounds", "13 assignments per round")
    assert_rule(text, "reduce only unspecified settings", "stated priority", "ask once before dispatch", "wait for")


def test_only_a_requested_round_count_continues_past_verified_success() -> None:
    text = SKILL.read_text()
    assert_rule(text, "exact round count", "fresh hypotheses after success", "binding limit", "report the shortfall")
    assert_rule(text, "maximum or a preset", "stop on verified success", "passing results from all rounds")


@pytest.mark.contract("CAP-DIST-essential-bundle#protected-experiment")
def test_a_viable_design_keeps_its_execution_budget_after_the_first_test() -> None:
    text = SKILL.read_text()
    assert_rule(text, "for each designer", "one promising compliant design", "later hypotheses")
    assert_rule(text, "same assignment", "budget for revisions", "independent scoring")
    assert_rule(text, "strongest reasoning", "design and implementation", "never downgrade")
    assert_rule(
        text, "extreme goal", "stop and return rules", "measurement and revision", "before declaring an orthodox win"
    )
    assert_rule(text, "if a track stalls", "continue the others", "before ranking")


@pytest.mark.contract("CAP-DIST-essential-bundle#moonshot-selection")
def test_the_coordinator_audits_the_evaluation_and_distinguishes_partial_results() -> None:
    text = SKILL.read_text()
    assert_rule(text, "what it intends", "what it implements", "observed in use", "hypotheses", "unknown")
    assert_rule(text, "current path", "proxy", "limit claims")
    assert_rule(text, "orthodox worker", "current behavior evidence", "baseline")
    assert_rule(text, "before dispatch", "already implemented", "designed but inactive", "partial", "new or unknown")
    assert_rule(text, "difference to test", "baseline scores private", "actual use and effect", "missing step")
    assert_rule(text, "passed", "current practice", "migration and maintenance", "only a proxy")
    assert_rule(text, "apply only", "demonstrated improvement", "justified adoption")
    assert_rule(text, "before locking", "without improving the outcome", "loopholes", "unreliable comparison")
    assert_rule(text, "both sides have tested attempts", "round is accounted for", "stop on verified success")
    assert_rule(text, "successful probe alone", "partial evidence")
    assert_rule(text, "verified refutation", "only a complete candidate can win")
    assert_rule(text, "independently rerun", "read-only plan", "never report it as a working fix")
    assert_rule(text, "at the cap", "specific experiment", "cost", "new budget", "keep the designer's goal extreme")


@pytest.mark.contract("CAP-DIST-essential-bundle#moonshot-cleanup")
def test_partial_gains_survive_cleanup_without_automatic_publication() -> None:
    assert_rule(SKILL.read_text(), "before cleanup", "verified partial gains", "reproduction steps", "within authority")
