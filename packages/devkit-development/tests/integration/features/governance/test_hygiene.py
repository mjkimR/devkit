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
    write(root, f"docs/work/proposals/PROP-{slug}/proposal.md", f"---\nid: PROP-{slug}\nstatus: {status}\n---\n# x\n")


@pytest.mark.contract("CAP-DLV-proposal-planning#rejection-discards-the-planning-branch")
def test_rejected_proposals_are_reported_until_they_are_cleaned_up(tmp_path: Path) -> None:
    assert rejected_proposals(tmp_path) is None  # no spec bundle: left alone
    (tmp_path / ".devkit/managed/development").mkdir(parents=True)
    _proposal(tmp_path, "kept", "draft")
    assert rejected_proposals(tmp_path) is None
    _proposal(tmp_path, "gone", "rejected")
    write(tmp_path, "docs/work/proposals/PROP-single.md", "---\nid: PROP-single\nstatus: rejected\n---\n# x\n")
    found = rejected_proposals(tmp_path)
    assert found is not None
    assert [(w.code, w.message) for w in found] == [
        ("SPEC_PROPOSAL_REJECTED_PENDING", "docs/work/proposals/PROP-gone is rejected and still in the base"),
        ("SPEC_PROPOSAL_REJECTED_PENDING", "docs/work/proposals/PROP-single.md is rejected and still in the base"),
    ]
    fix = found[0].fix or ""
    for part in (
        "-S'status: rejected' -- docs/work/proposals/PROP-gone/proposal.md",
        "rejection procedure (the spec skill's references/proposal-rejection.md)",
        "rejection ADR when the rejection is lasting",
        "revert of what the merged Planning branch changed outside docs/work/proposals/PROP-gone",
        "deletion of docs/work/proposals/PROP-gone",
    ):
        assert part in fix


@pytest.mark.contract("CAP-DLV-proposal-planning#rejection-discards-the-planning-branch")
def test_the_hygiene_run_shows_them_through_the_installed_entry_point(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/development").mkdir(parents=True)
    _proposal(tmp_path, "gone", "rejected")
    result = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "hygiene", "-w", str(tmp_path)])
    assert "(SPEC_PROPOSAL_REJECTED_PENDING) docs/work/proposals/PROP-gone is rejected" in result.stderr


def test_finished_milestones_report_only_unsettled_anchor_members(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/development").mkdir(parents=True)
    for status in ("done", "dropped"):
        write(tmp_path, f"docs/work/roadmap/MS-{status}.md", f"---\nid: MS-{status}\nstatus: {status}\n---\n")
        write(
            tmp_path,
            f"docs/work/proposals/PROP-{status}/proposal.md",
            f"---\nid: PROP-{status}\nstatus: draft\nmilestone: MS-{status}\n---\n",
        )
    write(
        tmp_path,
        "docs/work/proposals/PROP-rejected/proposal.md",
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
    (tmp_path / ".devkit/managed/development").mkdir(parents=True)
    write(tmp_path, "docs/work/roadmap/MS-done.md", "---\nid: MS-done\nstatus: done\naliases: [MS-old]\n---\n")
    write(
        tmp_path,
        "docs/work/proposals/PROP-member/proposal.md",
        "---\nid: PROP-member\nstatus: draft\nmilestone: MS-old\n---\n",
    )
    found = rejected_proposals(tmp_path) or []
    warnings = [w for w in found if w.code == "SPEC_MILESTONE_DONE_UNSETTLED"]
    assert len(warnings) == 1 and "PROP-member" in warnings[0].message


PATH = "docs/behavior/capabilities/a/CAP-A-x.md"


def _planned_workspace(root: Path) -> None:
    (root / ".devkit/managed/development").mkdir(parents=True)
    _proposal(root, "accepted", "accepted")
    _proposal(root, "rejected", "rejected")
    write(root, "specs/2026-12/20261201-done/spec.md", "---\nid: SPEC-done\nstatus: completed\n---\n# x\n")
    write(
        root,
        PATH,
        "---\nid: CAP-A-x\nstatus: active\n---\n"
        "1. **Bare**: [planned] text\n"  # line 5
        "2. **Legacy Open**: [planned: PROP-accepted] text\n"
        "3. **Legacy Rejected**: [planned: PROP-rejected] text\n"
        "4. **Legacy Done**: [planned: SPEC-done] text\n"
        "5. **Empty**: [planned:] text\n"
        "6. **Partial Arg**: [partial: PROP-x] text\n"
        "7. **Partial**: [partial] holds on macOS only\n"
        "8. **Current**: text\n"
        "9. **Review**: [review] judged by review\n",
    )
    write(
        root,
        "docs/behavior/capabilities/b/CAP-B-y.md",
        "---\nid: CAP-B-y\nstatus: active\n---\n1. **Later**: [planned] x\n",
    )
    write(root, "src/live.py", "")
    planned = "---\nid: {id}\nstatus: {status}\n{extra}---\n# x\n"
    for path, document_id, status, extra in (
        (
            "docs/behavior/capabilities/c/CAP-C-live.md",
            "CAP-C-live",
            "planned",
            "entrypoints:\n  - src/live.py\n  - src/\n",
        ),
        (
            "docs/behavior/capabilities/c/CAP-C-half.md",
            "CAP-C-half",
            " Planned ",
            "entrypoints: [src/live.py, src/gone.py]\n",
        ),
        ("docs/behavior/capabilities/c/CAP-C-none.md", "CAP-C-none", "planned", ""),
        ("docs/behavior/capabilities/c/CAP-C-old.md", "CAP-C-old", "retired", "entrypoints: [src/live.py]\n"),
        ("docs/behavior/usecases/c/UC-later.md", "UC-later", "planned", ""),
    ):
        write(root, path, planned.format(id=document_id, status=status, extra=extra))


@pytest.mark.contract("CAP-GOV-spec-rules#planned-rule-notices")
def test_planned_inventory_notices_read_no_work_status(tmp_path: Path) -> None:
    """``SPEC-decouple-planned-rule-markers`` AC-06."""
    bare = tmp_path / "bare"
    write(bare, "docs/behavior/capabilities/a/CAP-A-y.md", "---\nid: CAP-A-y\n---\n1. **A**: [planned: X] text\n")
    assert planned_rules(bare) is None  # no spec bundle: left alone
    _planned_workspace(tmp_path)
    found = planned_rules(tmp_path)
    assert found is not None
    assert [(n.code, n.level, n.message, n.target_files) for n in found] == [
        ("SPEC_PLANNED_MALFORMED", Level.NOTICE, "CAP-A-x#legacy-open has a malformed planned marker", (f"{PATH}:6",)),
        (
            "SPEC_PLANNED_MALFORMED",
            Level.NOTICE,
            "CAP-A-x#legacy-rejected has a malformed planned marker",
            (f"{PATH}:7",),
        ),
        ("SPEC_PLANNED_MALFORMED", Level.NOTICE, "CAP-A-x#legacy-done has a malformed planned marker", (f"{PATH}:8",)),
        ("SPEC_PLANNED_MALFORMED", Level.NOTICE, "CAP-A-x#empty has a malformed planned marker", (f"{PATH}:9",)),
        ("SPEC_PARTIAL_MALFORMED", Level.NOTICE, "CAP-A-x#partial-arg has a malformed partial marker", (f"{PATH}:10",)),
        (
            "SPEC_PLANNED_DOCUMENT_LIVE",
            Level.NOTICE,
            "CAP-C-live is status: planned but all of its entrypoints exist",
            ("docs/behavior/capabilities/c/CAP-C-live.md",),
        ),
        (
            "SPEC_PLANNED_INVENTORY",
            Level.NOTICE,
            "planned inventory: 6 planned rules, 2 partial rules, 4 planned documents",
            ("CAP-A-x", "CAP-B-y"),
        ),
    ]
    codes = {n.code for n in found}
    assert not codes & {"SPEC_PLANNED_WITHOUT_WORK", "SPEC_PLANNED_WORK_ENDED", "SPEC_REVIEW_MALFORMED"}
    assert "bare-planned" not in " ".join(n.message for n in found)
    fix = found[0].fix or ""
    assert "Write a bare [planned]" in fix and "open proposal or spec" in fix and "spec-sync or close" in fix
    assert all(n.fix for n in found)


@pytest.mark.contract("CAP-GOV-spec-rules#planned-rule-notices")
def test_the_inventory_needs_planned_direction_and_names_no_capability_without_a_planned_rule(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/development").mkdir(parents=True)
    write(
        tmp_path, "docs/behavior/capabilities/a/CAP-A-x.md", "---\nid: CAP-A-x\nstatus: active\n---\n1. **A**: text\n"
    )
    assert planned_rules(tmp_path) is None
    write(
        tmp_path,
        "docs/behavior/capabilities/a/CAP-A-x.md",
        "---\nid: CAP-A-x\nstatus: active\n---\n1. **A**: [partial] x\n",
    )
    (inventory,) = planned_rules(tmp_path) or []
    assert (inventory.code, inventory.target_files) == ("SPEC_PLANNED_INVENTORY", ())
    assert inventory.message == "planned inventory: 0 planned rules, 1 partial rules, 0 planned documents"


@pytest.mark.contract("CAP-GOV-spec-rules#never-blocking", "CAP-GOV-spec-rules#planned-rule-notices")
def test_the_hygiene_run_shows_planned_rule_notices_and_exits_zero(tmp_path: Path) -> None:
    _planned_workspace(tmp_path)
    before = (tmp_path / PATH).read_text()
    result = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "hygiene", "-w", str(tmp_path)])
    assert result.exit_code == 0
    assert "(SPEC_PLANNED_MALFORMED) CAP-A-x#legacy-open has a malformed planned marker" in result.stderr
    assert "(SPEC_PARTIAL_MALFORMED) CAP-A-x#partial-arg" in result.stderr
    assert "(SPEC_PLANNED_DOCUMENT_LIVE) CAP-C-live" in result.stderr
    assert "(SPEC_PLANNED_INVENTORY) planned inventory" in result.stderr
    assert "SPEC_PLANNED_WORK_ENDED" not in result.stderr and "SPEC_PLANNED_WITHOUT_WORK" not in result.stderr
    assert f"[TARGET] {PATH}:6" in result.stderr
    assert (tmp_path / PATH).read_text() == before
    linter = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "linter", "-w", str(tmp_path)])
    assert "SPEC_PLANNED" not in linter.stderr


@pytest.mark.contract("CAP-GOV-spec-rules#planned-rule-notices")
def test_planned_notices_cover_the_rules_of_an_invariant_document(tmp_path: Path) -> None:
    (tmp_path / ".devkit/managed/development").mkdir(parents=True)
    path = "docs/direction/invariants/a/INV-lock.md"
    write(
        tmp_path,
        path,
        "---\nid: INV-lock\nstatus: active\n---\n"
        "1. **Bare**: [planned] text\n"  # line 5
        "2. **Legacy**: [planned: PROP-x] text\n"
        "3. **Partial Arg**: [partial: PROP-x] text\n"
        "4. **Current**: text\n",
    )
    write(
        tmp_path,
        "docs/direction/invariants/a/INV-current.md",
        "---\nid: INV-current\nstatus: active\n---\n1. **A**: text\n",
    )
    # A kind without rules has none to report, whatever its numbered items say.
    write(
        tmp_path,
        "docs/behavior/usecases/a/UC-x.md",
        "---\nid: UC-x\nstatus: active\n---\n1. **A**: [planned: PROP-x] text\n",
    )
    found = planned_rules(tmp_path) or []
    assert [(n.code, n.message, n.target_files) for n in found] == [
        ("SPEC_PLANNED_MALFORMED", "INV-lock#legacy has a malformed planned marker", (f"{path}:6",)),
        ("SPEC_PARTIAL_MALFORMED", "INV-lock#partial-arg has a malformed partial marker", (f"{path}:7",)),
        (
            "SPEC_PLANNED_INVENTORY",
            "planned inventory: 2 planned rules, 1 partial rules, 0 planned documents",
            ("INV-lock",),
        ),
    ]
