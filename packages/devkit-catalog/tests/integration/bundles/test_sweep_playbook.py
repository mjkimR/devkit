"""The `maintenance/sweep` playbook: one router with four checklist references (SPEC-maintenance-sweep)."""

import re
from pathlib import Path

import pytest
from distsupport.bundle_text import bundle_reader, flat
from distsupport.guidance import assert_rule

ROOT = Path(__file__).parents[3] / "src/devkit_catalog/maintenance/bundle/playbooks/sweep"
SWEEP = bundle_reader(ROOT)
REFERENCES = ("references/refactor.md", "references/performance.md", "references/tests.md", "references/docs-drift.md")


def _description() -> str:
    header = SWEEP.raw("SKILL.md").split("\n---\n", 1)[0]
    return flat(header.split("description:", 1)[1])


@pytest.mark.contract("CAP-DLV-maintenance-sweep#entry")
def test_router_states_the_entry_gate_once() -> None:  # AC-02
    assert_rule(_description(), "maintenance sweep", "user-selected", "refactor", "performance", "tests", "docs drift")
    skill = SWEEP.raw("SKILL.md")
    assert_rule(skill, "only when", "invoked or confirmed", "`devkit playbook get maintenance/sweep`")
    assert_rule(skill, "invocation", "scheduled trigger", "clean check", "authorize no change")
    assert_rule(skill, "unattended run stops at the decision round", "nothing applied")
    for name in REFERENCES:
        text = SWEEP.text(name).lower()
        assert "invoked or confirmed" not in text, name
        assert "unattended" not in text, name
        assert "| disposition |" not in text, name


@pytest.mark.contract("CAP-DLV-maintenance-sweep#one-decision-round")
def test_router_holds_order_routing_findings_and_one_decision_round() -> None:  # AC-02
    skill = SWEEP.raw("SKILL.md")
    rows = [line for line in skill.splitlines() if line.startswith("| ") and "`references/" in line]
    assert [re.findall(r"`(references/[a-z-]+\.md)`", row) for row in rows] == [[name] for name in REFERENCES]
    assert all(row.count("|") == 4 and row.split("|")[3].strip() for row in rows)
    assert_rule(skill, "`p1`", "real bug")
    assert_rule(skill, "`p2`", "maintenance cost")
    assert_rule(skill, "`p3`", "nitpick", "do not present")
    assert_rule(skill, "every finding of the run in one message", "`p1` first")
    for disposition in ("| Change, behavior preserved |", "| Contract change |", "| Defer |", "| Keep |"):
        assert disposition in skill
    assert "| Behavior change or fix |" in skill
    assert_rule(skill, "unanswered finding pending")
    assert_rule(skill, "recheck head and dirty paths")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#route-through-the-development-workflow")
def test_agreed_findings_go_through_the_development_workflow() -> None:  # AC-03
    assert_rule(SWEEP.raw("SKILL.md"), "agreed findings", "repository's normal development workflow", "`/spec`")
    headings = {
        line.lstrip("#").strip().lower()
        for name in ("SKILL.md", *REFERENCES)
        for line in SWEEP.raw(name).splitlines()
        if line.startswith("#")
    }
    for procedure in ("branch", "subagent edits", "review loop", "integration", "commits", "applying"):
        assert not [heading for heading in headings if procedure in heading], procedure
    bodies = " ".join(SWEEP.text(name).lower() for name in ("SKILL.md", *REFERENCES))
    for step in ("git checkout", "git switch", "--no-verify", "commit each", "open a pull request", "merge the"):
        assert step not in bodies, step


@pytest.mark.contract("CAP-DLV-maintenance-sweep#area-checklists")
def test_refactor_checklist_keeps_review_criteria() -> None:  # AC-04
    raw = SWEEP.raw("references/refactor.md")
    for heading in ("### Code", "### Guidance", "### CLI"):
        assert heading in raw
    assert_rule(raw, "at least two current callers")
    for ground in ("Derivable", "Duplicated", "Enforced", "Shown unnecessary"):
        assert_rule(raw, ground)
    assert_rule(raw, "reachability", "`git grep`")
    assert_rule(raw, "call-site options")
    assert_rule(raw, "differential comparison", "extracted copy")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#area-checklists")
def test_performance_checklist_keeps_the_measurement_protocol() -> None:  # AC-05
    raw = SWEEP.raw("references/performance.md")
    assert_rule(raw, "time the real process from outside")
    assert_rule(raw, "warm-up", "five repetitions", "interleaved")
    assert_rule(raw, "exit code", "output digest")
    assert_rule(raw, "noise floor", "no measurable change")
    assert_rule(raw, "same session", "extracted copy")
    assert_rule(raw, "profiler inflation")
    assert_rule(raw, "behavior-preserving", "persisted formats")
    assert_rule(raw, "contract change", "removed option")
    assert_rule(raw, "differential comparison", "symbolic link loops")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#native-test-checks")
def test_tests_checklist_keeps_assessment_criteria() -> None:  # AC-06
    raw = SWEEP.raw("references/tests.md")
    assert_rule(raw, "affected-selection full fallbacks", "required final integrated-result checks")
    assert_rule(raw, "collection hooks", "before invoking any test or collection")
    assert_rule(raw, "keep the existing required commands synchronous")
    assert_rule(raw, "comparable measurements")
    assert_rule(raw, "read this section when the consumer uses pytest")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#docs-drift-without-spec")
def test_docs_drift_checklist_makes_spec_items_conditional() -> None:  # AC-07
    raw = SWEEP.raw("references/docs-drift.md")
    assert "## 2. Checks in every repository" in raw
    conditional = raw.split("## 3. Checks where the docs or spec bundles are installed", 1)
    assert len(conditional) == 2
    general, spec_items = conditional[0], conditional[1].split("## 4.", 1)[0]
    for command in ("devkit docs resolve", "devkit docs refs", "devkit docs evidence", "[planned]"):
        assert command not in general, command
        assert command in spec_items, command
    assert_rule(raw, "user", "decides which side is intended")
    assert_rule(raw, "supporting evidence for a rule", "never as a requirement")
    assert_rule(raw, "rule without a collected test", "neither a mismatch nor a coverage gap")
    assert_rule(raw, "rule marked `[planned]`", "`status: planned`", "as direction, not drift")
    assert_rule(raw, "implementation already shows", "(a stale marker)")
    assert_rule(raw, "entrypoints and git age only select candidates", "never prove it")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#compact-and-self-contained")
def test_playbook_is_compact_and_self_contained() -> None:  # AC-08
    files = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in ROOT.rglob("*") if path.is_file()}
    assert set(files) == {"SKILL.md", *REFERENCES}
    assert sum(len(data) for data in files.values()) <= 25600
    for name, data in files.items():
        assert len(data) <= 12288, name
        assert not re.search(rb"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB|RULE)-[A-Za-z0-9]", data), name
    for name in REFERENCES:
        assert not [other for other in REFERENCES if Path(other).name in SWEEP.raw(name)], name
