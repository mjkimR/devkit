"""Backlog follows the local draft status even when Planning refs exist."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from spec_support.proposals import TODAY, accept
from spec_support.scope import git, write

from devkit_spec.features.proposals import CreateProposalUseCase


def _repo(tmp_path: Path) -> Path:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    write(root, ".devkit/config.toml", "")
    for slug in ("local", "remote", "idle", "taken"):
        CreateProposalUseCase().execute(root, slug, today=TODAY)
    accept(root / CreateProposalUseCase().execute(root, "done", today=TODAY).path)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "proposals")
    git(root, "branch", "plan-local")
    git(root, "update-ref", "refs/remotes/origin/plan-remote", "HEAD")  # fetched from a remote
    return root


def _spec(root: Path, *args: str) -> object:
    return CliRunner().invoke(devkit_cli, ["spec", *args, "-w", str(root)])


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#discovery-is-dynamic",
    "CAP-DOCS-document-lookup#planning-status-overlay",
    "CAP-DOCS-document-lookup#shown-status",
)
def test_list_shows_branch_context_without_changing_status(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    result = CliRunner().invoke(devkit_cli, ["docs", "list", "proposal", "-w", str(root), "--format", "json"])
    shown = {d["id"]: d for d in json.loads(result.stdout)["documents"]}
    assert (shown["PROP-local"]["status"], shown["PROP-local"]["planning_branch"]) == ("draft", "plan-local")
    assert (shown["PROP-remote"]["status"], shown["PROP-remote"]["planning_branch"]) == (
        "draft",
        "origin/plan-remote",
    )
    assert shown["PROP-idle"]["status"] == "draft" and "planning_branch" not in shown["PROP-idle"]
    assert "status: draft" in (root / "docs/work/proposals/PROP-local/proposal.md").read_text()  # the base is unchanged
    text = CliRunner().invoke(devkit_cli, ["docs", "list", "proposal", "--status", "draft", "-w", str(root)])
    assert "PROP-local" in text.stdout and "planning_branch=plan-local" in text.stdout and "PROP-idle" in text.stdout
    assert "DOCS_LIST_STATUS_UNKNOWN" not in text.stderr  # the filter and the known statuses agree


@pytest.mark.contract("CAP-DOCS-document-lookup#shown-status")
def test_draft_filter_still_matches_when_every_draft_has_a_branch(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    for slug in ("remote", "idle", "taken"):
        git(root, "branch", f"plan-{slug}")
    git(root, "update-ref", "-d", "refs/remotes/origin/plan-remote")
    text = CliRunner().invoke(devkit_cli, ["docs", "list", "proposal", "--status", "draft", "-w", str(root)])
    assert text.exit_code == 0 and "total=4 " in text.stdout and "DOCS_LIST_STATUS_UNKNOWN" not in text.stderr


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning",
    "CAP-DLV-proposal-authoring#planning-policy",
)
def test_backlog_changes_only_a_draft(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    for slug in ("idle", "local", "remote"):
        ok = CliRunner().invoke(devkit_cli, ["spec", "proposal", "check", slug, "-w", str(root)])
        assert ok.exit_code == 0 and "editable=yes" in ok.stdout
    for slug, reason in (("done", "accepted"), ("taken", "reviewing")):
        if slug == "taken":
            anchor = root / "docs/work/proposals/PROP-taken/proposal.md"
            anchor.write_text(anchor.read_text().replace("status: draft", "status: reviewing"))
        refused = CliRunner().invoke(
            devkit_cli, ["spec", "proposal", "check", slug, "-w", str(root), "--format", "json"]
        )
        error = json.loads(refused.stdout)["error"]
        # The check's negative answer: exit 1, a workflow guardrail (BLOCKED).
        assert refused.exit_code == 1 and error["code"] == "SPEC_PROPOSAL_IN_PLANNING" and reason in error["message"]
        assert error["advisory"]["mode"] == "BLOCKED"
        assert (
            "a rejection" in error["advisory"]["fix"]
            and "(the spec skill's references/proposal-rejection.md)" in error["advisory"]["fix"]
        )
    missing = CliRunner().invoke(devkit_cli, ["spec", "proposal", "check", "nothing", "-w", str(root)])
    assert missing.exit_code == 2 and "SPEC_PROPOSAL_NOT_FOUND" in missing.stderr
    assert "[TARGET] docs/work/proposals/PROP-nothing/proposal.md" in missing.stderr


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning",
    "CAP-DLV-proposal-authoring#planning-policy",
)
def test_padr_allows_drafts_regardless_of_branch(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    for slug in ("idle", "local", "remote"):
        result = CliRunner().invoke(devkit_cli, ["spec", "proposal", "padr", slug, f"Pick {slug}", "-w", str(root)])
        assert result.exit_code == 0, result.output


@pytest.mark.contract("CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning")
def test_decomposition_recovery_is_specific_and_preserves_source(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    for slug in ("local", "remote", "done"):
        parent = root / f"docs/work/proposals/PROP-{slug}/proposal.md"
        before = parent.read_bytes()
        result = CliRunner().invoke(
            devkit_cli,
            ["spec", "proposal", "new", f"child-{slug}", "--decomposed-from", f"PROP-{slug}", "-w", str(root)],
        )
        assert parent.read_bytes() == before
        if slug != "done":
            assert result.exit_code == 0, result.output
            assert (
                f"decomposed_from: PROP-{slug}"
                in (root / f"docs/work/proposals/PROP-child-{slug}/proposal.md").read_text()
            )
            continue
        assert result.exit_code == 2
        assert "SPEC_PROPOSAL_IN_PLANNING" in result.stderr
        for instruction in ("Host", "draft Backlog", "close open questions", "existing approval", "proposal check"):
            assert instruction in result.stderr
        assert not (root / "docs/work/proposals/PROP-child-done").exists()
