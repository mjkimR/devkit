"""The `maintenance/sweep` playbook: one router with five checklist references.

SPEC-maintenance-sweep, extended by SPEC-maintenance-sweep-checklists.
"""

import re
from pathlib import Path

import pytest
from distsupport.bundle_text import bundle_reader, flat
from distsupport.guidance import assert_rule

ROOT = Path(__file__).parents[3] / "src/devkit_catalog/maintenance/bundle/playbooks/sweep"
SWEEP = bundle_reader(ROOT)
REFERENCES = (
    "references/cli-surface.md",
    "references/refactor.md",
    "references/performance.md",
    "references/tests.md",
    "references/docs-drift.md",
)


def _description() -> str:
    header = SWEEP.raw("SKILL.md").split("\n---\n", 1)[0]
    return flat(header.split("description:", 1)[1])


@pytest.mark.contract("CAP-DLV-maintenance-sweep#entry")
def test_router_states_the_entry_gate_once() -> None:  # AC-02
    assert_rule(
        _description(),
        "maintenance sweep",
        "user-selected",
        "cli surface",
        "refactor",
        "performance",
        "tests",
        "docs drift",
    )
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


def test_router_detects_areas_and_records_the_baseline() -> None:  # SPEC-maintenance-sweep-checklists AC-01
    skill = SWEEP.raw("SKILL.md")
    assert_rule(skill, "detect", "which areas apply", "cli entry point", "`[project.scripts]`", "unclear")
    assert_rule(skill, "test command", "documents none", "`no tests`")
    assert_rule(skill, "baseline check command and its result", "failing test ids")
    assert_rule(skill, "more than one batch", "one cross-batch finder")
    assert_rule(skill, "qualified name or path", "bare word", "proves nothing")
    assert_rule(skill, "chasing `p2` to zero invites over-cleanup")
    assert_rule(skill, "ai origin and line count are never findings")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#cli-surface")
def test_cli_surface_checklist_rates_commands_by_usage_evidence() -> None:  # SPEC-maintenance-sweep-checklists AC-02
    raw = SWEEP.raw("references/cli-surface.md")
    assert_rule(raw, "`[project.scripts]`", "full tree")
    assert_rule(raw, "`--help`")
    assert_rule(raw, "full command path", "never by its last word")
    assert_rule(raw, "qualified command path", "handler symbol", "never a bare word")
    classes = raw.split("A command with no usage can still be needed.", 1)[1].split("## 4.", 1)[0]
    assert len(re.findall(r"^\d+\. ", classes, flags=re.MULTILINE)) >= 6
    assert_rule(raw, "low", "removal candidate only with every evidence class clean")
    assert_rule(raw, '"no usage data"', "own explicit confirmation")
    assert_rule(raw, "removal", "contract change")
    assert_rule(raw, "usage error (exit code 2)")
    assert_rule(raw, "replacement runs")
    for question in ("Overlap:", "Fragmented:", "Naming:", "Output volume:", "Help:"):
        assert question in raw
    assert "### CLI" not in SWEEP.raw("references/refactor.md")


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
    for heading in ("### Code", "### Guidance"):
        assert heading in raw
    assert_rule(raw, "dead-code tool", "run it first", "install none")  # SPEC-maintenance-sweep-checklists AC-05
    for tier in ("- 100:", "- 90:", "- 60:"):
        assert tier in raw
    assert_rule(raw, "- 60:", "reachability evidence")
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
    # SPEC-maintenance-sweep-checklists AC-04
    assert_rule(raw, "per-call construction", "client")
    assert_rule(raw, "missing timeouts")
    assert_rule(raw, "quadratic membership")
    assert_rule(raw, "n+1", "requires the counted queries or calls", "`not countable`")
    assert_rule(raw, "startup imports", "import-time trace")
    assert_rule(raw, "record per finding", "measurement (")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#native-test-checks")
def test_tests_checklist_keeps_assessment_criteria() -> None:  # AC-06
    raw = SWEEP.raw("references/tests.md")
    assert_rule(raw, "affected-selection full fallbacks", "required final integrated-result checks")
    assert_rule(raw, "collection hooks", "before invoking any test or collection")
    assert_rule(raw, "keep the existing required commands synchronous")
    assert_rule(raw, "comparable measurements")
    assert_rule(raw, "read this section when the consumer uses pytest")
    # SPEC-maintenance-sweep-checklists AC-03
    assert_rule(raw, "after the resource inspection", "slowest-tests report", "`pytest --durations=0 -rxxs`")
    assert_rule(raw, "skip, xfail and focus markers", "xfail that now passes")
    assert_rule(raw, "`no tests`", "run nothing")
    for smell in ("fixed sleep", "unseeded randomness", "never runs", "mock was called", "test-only method"):
        assert_rule(raw, smell)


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
    # SPEC-maintenance-sweep-checklists AC-06
    assert_rule(raw, "record per finding one label")
    for label in ("`WRONG`:", "`STALE`:", "`MISSING`:", "`CONFLICT`:"):
        assert_rule(raw, label)
    assert_rule(raw, "volatile detail", "the code already defines")
    # SPEC-bundle-guidance-dedup: link and CLI-citation checks point to the rules run instead of restating it
    assert_rule(general, "`devkit rules check <path>`", "broken relative links", "invalid `devkit` command citations")
    assert_rule(general, "do not recheck those by hand")
    assert_rule(general, "Where `devkit rules check` runs the built-in link and CLI rules")
    assert_rule(general, "Otherwise check relative links and `devkit` citations by hand")
    assert_rule(
        general,
        "anchor, path, project command and option, environment variable and configuration key the rules do not check",
        "read `--help` or the argument parser",
    )
    assert "Relative links and anchors resolve" not in general


@pytest.mark.contract("CAP-DLV-maintenance-sweep#compact-and-self-contained")
def test_playbook_is_compact_and_self_contained() -> None:  # AC-08; SPEC-maintenance-sweep-checklists AC-07
    files = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in ROOT.rglob("*") if path.is_file()}
    assert set(files) == {"SKILL.md", *REFERENCES}
    assert sum(len(data) for data in files.values()) <= 36864
    for name, data in files.items():
        assert len(data) <= 12288, name
        assert not re.search(rb"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB|RULE)-[A-Za-z0-9]", data), name
    for name in REFERENCES:
        assert not [other for other in REFERENCES if Path(other).name in SWEEP.raw(name)], name
