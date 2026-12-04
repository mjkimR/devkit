"""The ``devkit.hygiene`` extension: rejected proposals waiting for their cleanup."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from spec_support.scope import write

from devkit_spec.features.governance.usecases.hygiene import rejected_proposals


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
