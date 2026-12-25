from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from spec_support.types import Write

from devkit_spec.features.proposals import PruneProposalsUseCase


def test_only_empty_trees_are_removed(workspace: Path, write: Write) -> None:
    (workspace / "docs/work/proposals/PROP-done/decisions").mkdir(parents=True)
    (workspace / "docs/work/proposals/PROP-done/materials").mkdir()
    write("docs/work/proposals/PROP-live/proposal.md", "x\n")
    write("docs/work/proposals/PROP-notes/materials/note.txt", "kept\n")
    assert PruneProposalsUseCase().execute(workspace) == ["docs/work/proposals/PROP-done"]
    assert not (workspace / "docs/work/proposals/PROP-done").exists()
    assert (workspace / "docs/work/proposals/PROP-live/proposal.md").is_file()
    assert (workspace / "docs/work/proposals/PROP-notes/materials/note.txt").is_file()
    assert PruneProposalsUseCase().execute(workspace) == []


def test_a_slug_prunes_one_proposal(workspace: Path) -> None:
    (workspace / "docs/work/proposals/PROP-a").mkdir(parents=True)
    (workspace / "docs/work/proposals/PROP-b").mkdir()
    assert PruneProposalsUseCase().execute(workspace, "a") == ["docs/work/proposals/PROP-a"]
    assert (workspace / "docs/work/proposals/PROP-b").is_dir()


def test_prune_only_approved_physical_home(workspace: Path) -> None:
    previous = "docs/proposals/PROP-a"
    grouped = "docs/work/proposals/PROP-a"
    for unit in (previous, grouped):
        (workspace / unit).mkdir(parents=True)
    assert PruneProposalsUseCase().execute(workspace, "a", approved=(grouped,)) == [grouped]
    assert (workspace / previous).is_dir()
    assert not (workspace / grouped).exists()


def test_cli(workspace: Path) -> None:
    (workspace / "docs/work/proposals/PROP-a/materials").mkdir(parents=True)

    def run(*args: str) -> str:
        return CliRunner().invoke(devkit_cli, ["spec", "proposal", "prune", *args, "-w", str(workspace)]).stdout

    assert (
        run("--format", "json") == json.dumps({"pruned": ["docs/work/proposals/PROP-a"]}, separators=(",", ":")) + "\n"
    )
    assert run() == "[OK: nothing to prune]\n"
