"""Opt-in pilot debrief skill deployment and its instruction boundaries (SPEC-pilot-debrief)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
BUNDLE = PACKAGE / "src/devkit_catalog/pilot_debrief/bundle"
SKILL = BUNDLE / "skills/pilot-debrief"
HOSTS = ["codex", "claude-code", "antigravity"]


def _installed() -> list[InstalledBundle]:
    bundle = load_bundle(BUNDLE)
    return [InstalledBundle("devkit-catalog", bundle.version, bundle)]


def _skill() -> str:
    return (SKILL / "SKILL.md").read_text()


def _start() -> str:
    return (SKILL / "references/start-mode.md").read_text()


@pytest.mark.contract(
    "CAP-DLV-pilot-debrief#opt-in-entry",
    "CAP-DLV-pilot-debrief#explicit-invocation",
    "CAP-DLV-pilot-debrief#inline-debrief",
)
def test_explicit_selection_projects_one_user_only_skill(tmp_path: Path) -> None:  # AC-01
    update_config(tmp_path, agents=HOSTS)
    sync_project(tmp_path, _installed())
    assert not (tmp_path / ".devkit/managed/pilot-debrief").exists()
    update_config(tmp_path, presets={"pilot-debrief": ["core"]})
    sync_project(tmp_path, _installed())
    managed = tmp_path / ".devkit/managed/pilot-debrief"
    assert {p.relative_to(managed).as_posix() for p in managed.rglob("*") if p.is_file()} == {
        "bundle.toml",
        "skills/pilot-debrief/SKILL.md",
        "skills/pilot-debrief/references/start-mode.md",
    }
    shared = tmp_path / ".agents/skills/pilot-debrief"
    claude = tmp_path / ".claude/skills/pilot-debrief"
    assert (shared / "SKILL.md").read_bytes() == (SKILL / "SKILL.md").read_bytes()
    assert yaml.safe_load((shared / "agents/openai.yaml").read_text())["policy"]["allow_implicit_invocation"] is False
    assert yaml.safe_load((claude / "SKILL.md").read_text().split("---", 2)[1])["disable-model-invocation"] is True
    for directory in (".codex/agents", ".claude/agents", ".agents/agents"):
        agents = tmp_path / directory
        assert not agents.exists() or not any("pilot" in p.name for p in agents.iterdir())
    for absent in (
        "docs",
        "specs",
        ".devkit/managed/development",
        ".devkit/managed/adaptive-dev",
        ".devkit/transient/pilot-debrief",
    ):
        assert not (tmp_path / absent).exists()
    # The distribution-owned bundle inventory may name the selection; no debrief guidance is added.
    guidance = (tmp_path / "AGENTS.md").read_text()
    assert all("pilot-debrief" not in line or "Installed:" in line for line in guidance.splitlines())


@pytest.mark.contract("CAP-DLV-pilot-debrief#independent-lifecycle")
def test_removal_preserves_logs_user_artifacts_and_other_bundles(tmp_path: Path) -> None:  # AC-09
    other = load_bundle(PACKAGE / "src/devkit_catalog/command_design/bundle")
    installed = [*_installed(), InstalledBundle("devkit-catalog", other.version, other)]
    update_config(tmp_path, agents=HOSTS, presets={"pilot-debrief": ["core"], "command-design": ["core"]})
    sync_project(tmp_path, installed)
    log = tmp_path / ".devkit/transient/pilot-debrief/run-abc123/observations.md"
    log.parent.mkdir(parents=True)
    log.write_text("Started: 10:00\nEntries:\n- guess: turn 2 - assumed scope\n")
    update_config(tmp_path, opt_out=["pilot-debrief"])
    sync_project(tmp_path, installed)
    assert not (tmp_path / ".agents/skills/pilot-debrief").exists()
    assert (tmp_path / ".devkit/managed/command-design").is_dir()
    assert log.read_text() == "Started: 10:00\nEntries:\n- guess: turn 2 - assumed scope\n"
    update_config(tmp_path, presets={"pilot-debrief": ["core"]})
    sync_project(tmp_path, installed)
    assert (tmp_path / ".agents/skills/pilot-debrief/SKILL.md").is_file()
    assert log.read_text() == "Started: 10:00\nEntries:\n- guess: turn 2 - assumed scope\n"


def test_installed_text_is_self_contained_and_routes_start_mode_conditionally() -> None:  # AC-03
    text = _skill()
    assert text.split("---", 2)[2].lstrip().splitlines()[2] == "Run only when the user explicitly invokes this entry."
    assert "Use only when the user explicitly invokes pilot-debrief." in text.split("---", 2)[1]
    assert set(re.findall(r"`(references/[a-z-]+\.md)`", text)) == {"references/start-mode.md"}
    assert_rule(text, "arguments begin with `start`", "`references/start-mode.md`")
    assert not (SKILL / "roles").exists()
    assert not (BUNDLE / "subagents").exists() and not (BUNDLE / "guidance").exists()
    for path in SKILL.rglob("*.md"):
        content = path.read_text()
        assert not re.search(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]", content), path
        assert len(path.read_bytes()) <= 12288, path


@pytest.mark.contract(
    "CAP-DLV-pilot-debrief#inline-debrief",
    "CAP-DLV-pilot-debrief#report-authority",
    "CAP-DLV-pilot-debrief#fix-candidates-shown-only",
)
def test_boundaries_keep_the_debrief_inline_and_conversation_first() -> None:  # AC-03, AC-07
    text = _skill()
    assert_rule(text, "inline", "delegate to no subagent")
    assert_rule(
        text, "report in conversation", "no file other than the observation log", "record no feedback", "commit"
    )
    assert_rule(text, "never stage, delete or move an observation log")
    assert_rule(text, "fix candidate", "without applying it", "separate user request", "project's own workflow")
    assert_rule(text, "no proposal, spec, decision record, envelope or approval")
    assert_rule(text, "no host session transcript")
    assert_rule(text, "pointer", "short paraphrase", "secrets", "credentials", "personal data")


@pytest.mark.contract("CAP-DLV-pilot-debrief#debrief-lenses")
def test_debrief_audits_evidence_through_four_lenses_and_states_coverage() -> None:  # AC-05
    text = _skill()
    assert_rule(text, "end start mode")
    assert_rule(text, "`.devkit/transient/pilot-debrief/`", "more than one", "ask the user")
    assert_rule(text, "visible session history", "observation log", "`git diff`", "verification")
    assert_rule(text, "adherence", "skipped", "contradicted", "misinterpreted")
    assert_rule(text, "silent workarounds and blockers")
    assert_rule(text, "user corrections")
    assert_rule(text, "avoidable exploration and round trips")
    assert_rule(text, "compacted", "coverage limit", "last log entry")


def test_report_leads_with_grouped_dispositions_and_names_the_log() -> None:  # AC-06
    text = _skill()
    assert_rule(text, "root cause", "one proposed disposition")
    for disposition in ("feedback item:", "fix candidate:", "dismissal:"):
        assert_rule(text, disposition)
    assert_rule(text, "coverage", "log path")
    assert_rule(text, "triage summary", "proposed disposition")
    assert text.index("Triage summary") < text.index("3. Evidence")


def test_selected_feedback_routes_by_installed_channel_and_approach() -> None:  # AC-08
    text = _skill()
    assert_rule(
        text,
        "`spec-feedback`",
        "`.agents/skills/spec-feedback/`",
        "`devkit config show`",
        "`sdd`",
        "that skill's procedure",
        "keep it in the report",
        "destination the user explicitly names",
        "existing format",
    )


@pytest.mark.contract("CAP-DLV-pilot-debrief#ignored-log-place")
def test_start_mode_writes_an_ignored_log_or_stays_in_conversation() -> None:  # AC-04
    text = _start()
    assert_rule(text, "mktemp -d .devkit/transient/pilot-debrief/run-XXXXXX")
    assert_rule(text, "git check-ignore --no-index --", "git ls-files --")
    assert_rule(text, "only when `git check-ignore` prints the path", "`git ls-files` prints nothing", "conversation")
    assert_rule(text, "start time", "focus areas")
    assert_rule(text, "up to three focus areas")
    assert_rule(text, "tell the user")
    assert_rule(text, "log location", "stays in conversation")
    assert_rule(text, "log writes can ask for permission")
    assert_rule(text, "`!pd`", "flags a moment")
    assert_rule(text, "`/pilot-debrief` ends start mode")
    assert_rule(text, "no questions, caution, narration or confirmation because of the observation")
    assert_rule(text, "end of the turn or the next natural pause", "never in the middle of a step")
    for trigger in (
        "guess at an ambiguous instruction",
        "did not report",
        "skipped, abandoned or contradicted",
        "user correction",
        "unexpected tool or workflow friction",
        "user-flagged moment",
    ):
        assert_rule(text, trigger)
    assert_rule(text, "never rewrite, stage, delete or move the log")
    assert_rule(text, "no feedback item or other record during the session")
