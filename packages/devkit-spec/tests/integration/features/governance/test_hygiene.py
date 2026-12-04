"""The ``devkit.hygiene`` extension: rejected proposals waiting for their cleanup."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit.advisory import Level
from devkit_dist.cli import cli as devkit_cli
from spec_support.scope import write

from devkit_spec.features.governance.usecases.hygiene import planned_rules, rejected_proposals


def _proposal(root: Path, slug: str, status: str) -> None:
    write(root, f"docs/proposals/PROP-{slug}/proposal.md", f"---\nid: PROP-{slug}\nstatus: {status}\n---\n# x\n")


@pytest.mark.contract("CAP-DLV-proposal-planning#rejection-discards-the-planning-branch")
def test_rejected_proposals_are_reported_until_they_are_cleaned_up(tmp_path: Path) -> None:
    assert rejected_proposals(tmp_path) is None  # no spec bundle: left alone
    (tmp_path / ".devkit/managed/spec").mkdir(parents=True)
    _proposal(tmp_path, "kept", "draft")
    assert rejected_proposals(tmp_path) is None
    _proposal(tmp_path, "gone", "rejected")
    write(tmp_path, "docs/proposals/PROP-single.md", "---\nid: PROP-single\nstatus: rejected\n---\n# x\n")
    found = rejected_proposals(tmp_path)
    assert found is not None
    assert [(w.code, w.message) for w in found] == [
        ("SPEC_PROPOSAL_REJECTED_PENDING", "docs/proposals/PROP-gone is rejected and still in the base"),
        ("SPEC_PROPOSAL_REJECTED_PENDING", "docs/proposals/PROP-single.md is rejected and still in the base"),
    ]
    fix = found[0].fix or ""
    for part in (
        "-S'status: rejected' -- docs/proposals/PROP-gone/proposal.md",
        "rejection procedure (sdd-proposal Gate rules)",
        "rejection ADR when the rejection is lasting",
        "revert of what the merged Planning branch changed outside docs/proposals/PROP-gone",
        "deletion of docs/proposals/PROP-gone",
    ):
        assert part in fix


@pytest.mark.contract("CAP-DLV-proposal-planning#rejection-discards-the-planning-branch")
def test_the_hygiene_run_shows_them_through_the_installed_entry_point(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/spec").mkdir(parents=True)
    _proposal(tmp_path, "gone", "rejected")
    result = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "hygiene", "-w", str(tmp_path)])
    assert "(SPEC_PROPOSAL_REJECTED_PENDING) docs/proposals/PROP-gone is rejected" in result.stderr


def test_finished_milestones_report_only_unsettled_anchor_members(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/spec").mkdir(parents=True)
    for status in ("done", "dropped"):
        write(tmp_path, f"docs/roadmap/MS-{status}.md", f"---\nid: MS-{status}\nstatus: {status}\n---\n")
        write(
            tmp_path,
            f"docs/proposals/PROP-{status}/proposal.md",
            f"---\nid: PROP-{status}\nstatus: draft\nmilestone: MS-{status}\n---\n",
        )
    write(
        tmp_path,
        "docs/proposals/PROP-rejected/proposal.md",
        "---\nid: PROP-rejected\nstatus: rejected\nmilestone: MS-done\n---\n",
    )
    write(
        tmp_path,
        "specs/2026-10/20261018-finished/spec.md",
        "---\nid: SPEC-finished\nstatus: completed\nmilestone: MS-done\n---\n",
    )
    found = rejected_proposals(tmp_path)
    assert found is not None
    warnings = [w for w in found if w.code.startswith("SPEC_MILESTONE_")]
    assert [w.code for w in warnings] == ["SPEC_MILESTONE_DONE_UNSETTLED", "SPEC_MILESTONE_DROPPED_UNSETTLED"]
    assert all("PROP-rejected" not in w.message and "SPEC-finished" not in w.message for w in warnings)
    assert all(w.fix and "Backlog" in w.fix for w in warnings)
    _proposal(tmp_path, "done", "rejected")
    _proposal(tmp_path, "dropped", "rejected")
    assert not [w for w in rejected_proposals(tmp_path) or [] if w.code.startswith("SPEC_MILESTONE_")]


def test_milestone_membership_counts_a_member_written_with_an_alias(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/spec").mkdir(parents=True)
    write(tmp_path, "docs/roadmap/MS-done.md", "---\nid: MS-done\nstatus: done\naliases: [MS-old]\n---\n")
    write(
        tmp_path,
        "docs/proposals/PROP-member/proposal.md",
        "---\nid: PROP-member\nstatus: draft\nmilestone: MS-old\n---\n",
    )
    found = rejected_proposals(tmp_path) or []
    warnings = [w for w in found if w.code == "SPEC_MILESTONE_DONE_UNSETTLED"]
    assert len(warnings) == 1 and "PROP-member" in warnings[0].message


def _planned_workspace(root: Path) -> None:
    (root / ".devkit/managed/spec").mkdir(parents=True)
    for slug, status in (("draft", "draft"), ("reviewing", "reviewing"), ("accepted", "accepted")):
        _proposal(root, slug, status)
    _proposal(root, "rejected", "rejected")
    for slug, status in (
        ("draft-spec", "draft"),
        ("planned-spec", "planned"),
        ("running", "in-progress"),
        ("done", "completed"),
        ("handed", "completed"),
    ):
        write(root, f"specs/2026-12/20261201-{slug}/spec.md", f"---\nid: SPEC-{slug}\nstatus: {status}\n---\n# x\n")
    write(
        root,
        "docs/capabilities/a/CAP-A-x.md",
        "---\nid: CAP-A-x\nstatus: active\n---\n"
        "1. **No ID**: [planned] text\n"  # line 5
        "2. **Wrong Kind**: [planned: ADR-x] text\n"
        "3. **Rejected**: [planned: PROP-rejected] text\n"
        "4. **Completed**: [planned: SPEC-done] text\n"
        "5. **Missing**: [planned: PROP-missing] text\n"
        "6. **Handed**: [planned: PROP-handed] text\n"
        "7. **Partial Arg**: [partial: PROP-x] text\n"
        "8. **Open Draft**: [planned: PROP-draft] text\n"
        "9. **Open Reviewing**: [planned: PROP-reviewing] text\n"
        "10. **Open Accepted**: [planned: PROP-accepted] text\n"
        "11. **Open Spec**: [planned: SPEC-draft-spec] text\n"
        "12. **Open Planned**: [planned: SPEC-planned-spec] text\n"
        "13. **Open Running**: [planned: SPEC-running] text\n"
        "14. **Partial**: [partial] holds on macOS only\n"
        "15. **Current**: text\n"
        "16. **Review Arg**: [review: guidance] text\n"
        "17. **Review**: [review] judged by review\n",
    )


@pytest.mark.contract("CAP-GOV-spec-rules#planned-rule-notices", "CAP-GOV-spec-rules#open-work-is-silent")
def test_planned_rule_markers_raise_notices_for_missing_and_ended_work(tmp_path: Path) -> None:
    bare = tmp_path / "bare"
    write(bare, "docs/capabilities/a/CAP-A-y.md", "---\nid: CAP-A-y\n---\n1. **A**: [planned] text\n")
    assert planned_rules(bare) is None  # no spec bundle: left alone
    _planned_workspace(tmp_path)
    found = planned_rules(tmp_path)
    assert found is not None
    path = "docs/capabilities/a/CAP-A-x.md"
    assert [(n.code, n.level, n.message, n.target_files) for n in found] == [
        (
            "SPEC_PLANNED_WITHOUT_WORK",
            Level.NOTICE,
            "CAP-A-x#no-id is planned without a proposal or spec",
            (f"{path}:5",),
        ),
        (
            "SPEC_PLANNED_WITHOUT_WORK",
            Level.NOTICE,
            "CAP-A-x#wrong-kind is planned without a proposal or spec",
            (f"{path}:6",),
        ),
        (
            "SPEC_PLANNED_WORK_ENDED",
            Level.NOTICE,
            "CAP-A-x#rejected is planned for PROP-rejected, which is rejected",
            (f"{path}:7",),
        ),
        (
            "SPEC_PLANNED_WORK_ENDED",
            Level.NOTICE,
            "CAP-A-x#completed is planned for SPEC-done, which is completed",
            (f"{path}:8",),
        ),
        (
            "SPEC_PLANNED_WORK_ENDED",
            Level.NOTICE,
            "CAP-A-x#missing is planned for PROP-missing, which does not exist",
            (f"{path}:9",),
        ),
        (
            "SPEC_PLANNED_WORK_ENDED",
            Level.NOTICE,
            "CAP-A-x#handed is planned for PROP-handed, which is completed",
            (f"{path}:10",),
        ),
        ("SPEC_PARTIAL_MALFORMED", Level.NOTICE, "CAP-A-x#partial-arg has a malformed partial marker", (f"{path}:11",)),
        ("SPEC_REVIEW_MALFORMED", Level.NOTICE, "CAP-A-x#review-arg has a malformed review marker", (f"{path}:20",)),
    ]
    assert all(n.fix for n in found)


@pytest.mark.contract("CAP-GOV-spec-rules#never-blocking", "CAP-GOV-spec-rules#planned-rule-notices")
def test_the_hygiene_run_shows_planned_rule_notices_and_exits_zero(tmp_path: Path) -> None:
    _planned_workspace(tmp_path)
    before = (tmp_path / "docs/capabilities/a/CAP-A-x.md").read_text()
    result = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "hygiene", "-w", str(tmp_path)])
    assert result.exit_code == 0
    assert "(SPEC_PLANNED_WITHOUT_WORK) CAP-A-x#no-id is planned without a proposal or spec" in result.stderr
    assert "(SPEC_PLANNED_WORK_ENDED) CAP-A-x#rejected is planned for PROP-rejected" in result.stderr
    assert "(SPEC_PARTIAL_MALFORMED) CAP-A-x#partial-arg" in result.stderr
    assert result.stderr.count("(SPEC_REVIEW_MALFORMED)") == 1
    assert "(SPEC_REVIEW_MALFORMED) CAP-A-x#review-arg" in result.stderr
    assert "[TARGET] docs/capabilities/a/CAP-A-x.md:5" in result.stderr
    assert "CAP-A-x#open-" not in result.stderr
    assert (tmp_path / "docs/capabilities/a/CAP-A-x.md").read_text() == before
    linter = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "linter", "-w", str(tmp_path)])
    assert "SPEC_PLANNED" not in linter.stderr
    assert "SPEC_REVIEW_MALFORMED" not in linter.stderr


@pytest.mark.contract("CAP-DLV-proposal-planning#planning-writes-planned-rules")
def test_a_planned_rule_on_the_base_names_an_accepted_proposal_or_open_spec(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/spec").mkdir(parents=True)
    _proposal(tmp_path, "accepted", "accepted")
    _proposal(tmp_path, "rejected", "rejected")
    for slug, status in (("open", "in-progress"), ("done", "completed")):
        write(tmp_path, f"specs/2026-12/20261201-{slug}/spec.md", f"---\nid: SPEC-{slug}\nstatus: {status}\n---\n")
    write(
        tmp_path,
        "docs/capabilities/a/CAP-A-p.md",
        "---\nid: CAP-A-p\nstatus: active\n---\n"
        "1. **Current**: text\n"
        "2. **New**: [planned: PROP-accepted] text\n"
        "3. **Changed**: [planned: SPEC-open] Replaces **Current**. text\n"
        "4. **Bare**: [planned] text\n"
        "5. **Rejected**: [planned: PROP-rejected] text\n"
        "6. **Delivered**: [planned: SPEC-done] text\n"
        "7. **Unknown**: [planned: PROP-unknown] text\n",
    )
    found = planned_rules(tmp_path) or []
    assert [(n.code, n.message.split(" ")[0]) for n in found] == [
        ("SPEC_PLANNED_WITHOUT_WORK", "CAP-A-p#bare"),
        ("SPEC_PLANNED_WORK_ENDED", "CAP-A-p#rejected"),
        ("SPEC_PLANNED_WORK_ENDED", "CAP-A-p#delivered"),
        ("SPEC_PLANNED_WORK_ENDED", "CAP-A-p#unknown"),
    ]
