"""An inaccessible document source must not look like a complete empty search."""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from contextlib import nullcontext
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

WRITING = ("choices", "--subject", "writing")
DECISIONS = ("list", "decision")
PASSAGE = (
    "Subject: writing\nOwning area: delivery\nScope: all\nChoice: #value\nBasis: Safety\n\n## Value\nOne writer.\n"
)


def _query(root: Path, *args: str, exit_code: int = 0) -> dict[str, Any]:
    result = CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(root), "--format", "json"])
    assert result.exit_code == exit_code and not result.stderr, result.output
    return json.loads(result.stdout)


def _fail_scan(monkeypatch: pytest.MonkeyPatch, directory: Path, *, interrupt: bool = False) -> None:
    scan = os.scandir

    def interrupted() -> Iterator[os.DirEntry[str]]:
        with scan(directory) as children:
            yield from children
        raise OSError("interrupted")

    def faulty(path: str | Path) -> Any:
        if Path(path) != directory:
            return scan(path)
        if interrupt:
            return nullcontext(interrupted())
        raise PermissionError(13, "Permission denied", str(directory))

    monkeypatch.setattr(os, "scandir", faulty)


@pytest.mark.contract("CAP-DOCS-document-lookup#partial-selection")
@pytest.mark.parametrize("blocked", ["docs", "docs/direction/steering"])
def test_lost_choice(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, blocked: str) -> None:
    write("docs/direction/steering/writing.md", PASSAGE)
    assert _query(workspace, *WRITING, "--strict")["total"] == 1
    _fail_scan(monkeypatch, workspace / blocked)
    data = _query(workspace, *WRITING)
    assert data["total"] == 0
    (warning,) = data["notices"]
    assert warning["code"] == "DOCS_CHOICES_INCOMPLETE"
    assert blocked in warning["message"] and "Permission denied" in warning["message"]
    assert str(workspace) not in str(warning) and warning["advisory"]["fix"]
    assert _query(workspace, *WRITING, "--strict", exit_code=1) == data


@pytest.mark.contract("CAP-DOCS-document-lookup#warnings-and-notices")
@pytest.mark.parametrize("interrupt", [False, True])
def test_keep_readable_decisions(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, interrupt: bool
) -> None:
    parent = "docs/direction/decisions"
    write(f"{parent}/a/one.md", "---\nid: ADR-one\nstatus: accepted\n---\n")
    write(f"{parent}/b/two.md", "---\nid: ADR-two\nstatus: accepted\n---\n")
    assert _query(workspace, *DECISIONS, "--strict")["total"] == 2
    blocked = parent if interrupt else f"{parent}/a"
    _fail_scan(monkeypatch, workspace / blocked, interrupt=interrupt)
    data = _query(workspace, *DECISIONS, "--strict", exit_code=1)
    assert [doc["id"] for doc in data["documents"]] == (["ADR-one", "ADR-two"] if interrupt else ["ADR-two"])
    (warning,) = data["notices"]
    assert warning["code"] == "DOCS_DOCUMENT_INVALID"
    assert blocked in warning["message"] and str(workspace) not in str(warning)
    assert "frontmatter" not in warning["advisory"]["fix"]


def test_failed_entry_keeps_later_choices(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> None:
    directory = workspace / "docs/direction/steering"
    write("docs/direction/steering/writing.md", PASSAGE)
    scan = os.scandir
    broken = Mock()
    broken.name = "blocked"
    broken.is_dir.side_effect = PermissionError(13, "Permission denied")

    def faulty(path: str | Path) -> Any:
        if Path(path) == directory:
            with scan(path) as entries:
                return nullcontext([broken, *entries])
        return scan(path)

    monkeypatch.setattr(os, "scandir", faulty)
    data = _query(workspace, *WRITING, "--strict", exit_code=1)
    assert data["total"] == 1 and "docs/direction/steering/blocked" in data["notices"][0]["message"]


@pytest.mark.parametrize("args", [WRITING, DECISIONS])
def test_empty_roots(workspace: Path, args: tuple[str, ...]) -> None:
    for directory in ("docs", "specs"):
        data = _query(workspace, *args, "--strict")
        assert data["total"] == 0 and not data["notices"]
        (workspace / directory).mkdir()


@pytest.mark.parametrize("args", [WRITING, DECISIONS])
def test_hidden_package(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, args: tuple[str, ...]) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    hidden = "docs/packages/mobile"
    (workspace / hidden).mkdir(parents=True)
    _fail_scan(monkeypatch, workspace / hidden)
    data = _query(workspace, *args, "--namespace", "global", "--strict")
    assert data["total"] == 0 and not data["notices"]
    visible = _query(workspace, *args, "--namespace", "mobile", "--strict", exit_code=1)
    assert hidden in visible["notices"][0]["message"]


@pytest.mark.parametrize(
    ("args", "anchor", "identity"),
    [
        (WRITING, "docs/work/proposals/PROP-mobile/proposal.md", "PROP-mobile"),
        (DECISIONS, "docs/work/proposals/PROP-mobile/proposal.md", "PROP-mobile"),
        (DECISIONS, "specs/2026-12/20261221-mobile/spec.md", "SPEC-mobile"),
    ],
)
def test_bundle_scan_follows_readable_anchor(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, args: tuple[str, ...], anchor: str, identity: str
) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname="mobile"\npath="apps/mobile"\n')
    private = (workspace / anchor).parent / "private"
    private.mkdir(parents=True)
    _fail_scan(monkeypatch, private)
    global_args = (*args, "--namespace", "global", "--strict")
    assert "private" in _query(workspace, *global_args, exit_code=1)["notices"][0]["message"]
    write(anchor, f"---\nid: {identity}\nnamespace: mobile\n---\n")
    assert not _query(workspace, *global_args)["notices"]
    mobile = _query(workspace, *args, "--namespace", "mobile", "--strict", exit_code=1)
    assert "private" in mobile["notices"][0]["message"]
