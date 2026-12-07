"""``devkit.docs.status_overlay``: overlays change the shown status and add fields; a broken one is left out with a
``DOCS_OVERLAY_FAILED`` warning, and ``list`` keeps working."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_core.core import extensions
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

from devkit_docs.features.documents.usecases import browse

CAPABILITY = "---\nid: CAP-CORE-x\ntitle: X\nsummary: The x capability.\nstatus: active\n---\n# X\n"


@dataclass(frozen=True)
class _Entry:
    name: str
    overlay: Callable[..., object] | None

    @property
    def value(self) -> str:
        return f"tests:{self.name}"

    def load(self) -> Callable[..., object]:
        if self.overlay is None:
            raise ImportError("no module named broken")
        return self.overlay


class _Unreadable(Mapping[str, Mapping[str, str]]):
    """A mapping that raises while it is read."""

    def __getitem__(self, key: str) -> Mapping[str, str]:
        raise KeyError(key)

    def __iter__(self) -> Iterator[str]:
        raise RuntimeError("iteration broke")

    def __len__(self) -> int:
        return 1


def _install(monkeypatch: pytest.MonkeyPatch, **overlays: Callable[..., object] | None) -> None:
    """Register ``overlays`` as the status overlay group only, so devkit's own command entry points still load."""
    entries = [_Entry(name, overlay) for name, overlay in overlays.items()]
    real = extensions.metadata.entry_points

    def entry_points(*, group: str) -> object:
        return entries if group == browse.OVERLAY_GROUP else real(group=group)

    monkeypatch.setattr(extensions.metadata, "entry_points", entry_points)


def _list(workspace: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "list", *args, "-w", str(workspace)])


def _reviewing(_root: Path, documents: Sequence[object]) -> Mapping[str, Mapping[str, str]]:
    return {"CAP-CORE-x": {"status": "reviewing", "owner": "planning"}}


@pytest.mark.contract("CAP-DOCS-document-lookup#shown-status", "CAP-DOCS-document-lookup#extra-fields")
def test_an_overlay_replaces_the_shown_status_and_adds_fields(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    write("docs/capabilities/core/CAP-CORE-x.md", CAPABILITY)
    _install(monkeypatch, a=_reviewing)
    text = _list(workspace)
    assert text.exit_code == 0, text.output
    assert "status=reviewing" in text.stdout and "owner=planning" in text.stdout
    record = json.loads(_list(workspace, "--status", "reviewing", "--format", "json").stdout)["documents"][0]
    assert record["status"] == "reviewing" and record["owner"] == "planning"


@pytest.mark.parametrize(
    "overlay",
    [
        lambda _root, _documents: (_ for _ in ()).throw(RuntimeError("overlay broke")),
        lambda _root, _documents: ["not", "a", "mapping"],
        pytest.param(
            lambda _root, _documents: {"CAP-CORE-x": {"title": "taken"}},
            marks=pytest.mark.contract("CAP-DOCS-document-lookup#reserved-fields"),
        ),
        pytest.param(
            lambda _root, _documents: {"CAP-CORE-x": {"active_work": "SPEC-x"}},
            marks=pytest.mark.contract("CAP-DOCS-document-lookup#reserved-fields"),
        ),
        lambda _root, _documents: {"CAP-CORE-x": {"status": 3}},
        lambda _root, _documents: _Unreadable(),
        lambda _root, _documents: {"CAP-CORE-x": {"a b": "c"}},
        lambda _root, _documents: {"CAP-CORE-x": {"": "c"}},
        None,
    ],
    ids=[
        "raises",
        "not a mapping",
        "reserved field",
        "reserved active_work",
        "non-text value",
        "unreadable",
        "spaced field",
        "empty field",
        "load fails",
    ],
)
@pytest.mark.contract("CAP-DOCS-document-lookup#failure-isolation")
def test_a_broken_overlay_is_left_out_with_a_warning(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, overlay: Callable[..., object] | None
) -> None:
    write("docs/capabilities/core/CAP-CORE-x.md", CAPABILITY)
    _install(monkeypatch, a=overlay, b=_reviewing)
    result = _list(workspace, "--format", "json")
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["documents"][0]["status"] == "reviewing"  # the working overlay still applies
    [notice] = payload["notices"]
    assert notice["code"] == "DOCS_OVERLAY_FAILED" and "extension: a" in notice["advisory"]["details"]


@pytest.mark.contract("CAP-DOCS-document-lookup#precedence", "CAP-DOCS-document-lookup#registration")
def test_a_later_overlay_wins_a_field_both_set(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> None:
    write("docs/capabilities/core/CAP-CORE-x.md", CAPABILITY)
    _install(monkeypatch, b=lambda _root, _documents: {"CAP-CORE-x": {"owner": "second"}}, a=_reviewing)
    record = json.loads(_list(workspace, "--format", "json").stdout)["documents"][0]
    assert record["owner"] == "second" and record["status"] == "reviewing"


@pytest.mark.contract("CAP-DOCS-document-lookup#failure-isolation")
def test_a_failed_overlay_is_a_warning_under_strict(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    write("docs/capabilities/core/CAP-CORE-x.md", CAPABILITY)
    _install(monkeypatch, a=None)
    assert _list(workspace).exit_code == 0
    assert _list(workspace, "--strict").exit_code == 1


@pytest.mark.contract("CAP-DOCS-document-lookup#display-only")
def test_an_overlay_writes_nothing_and_lookups_read_the_declared_status(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    write("docs/capabilities/core/CAP-CORE-x.md", CAPABILITY)
    write("docs/usecases/core/UC-a.md", "---\nid: UC-a\ntitle: A\nstatus: active\n---\nUses `CAP-CORE-x`.\n")
    _install(monkeypatch, a=_reviewing)
    files = {path: path.read_bytes() for path in workspace.rglob("*") if path.is_file()}

    def run(*args: str) -> Result:
        result = CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(workspace)])
        assert result.exit_code == 0, result.output
        return result

    listed = json.loads(run("list", "--format", "json").stdout)["documents"]
    assert {record["id"]: record["status"] for record in listed}["CAP-CORE-x"] == "reviewing"  # the overlay ran
    [resolved] = json.loads(run("resolve", "CAP-CORE-x", "--format", "json").stdout)["documents"]
    assert resolved["status"] == "active"
    assert run("refs", "UC-a").stdout.splitlines()[0].startswith("[REF: CAP-CORE-x ")
    assert " status=active " in run("refs", "UC-a").stdout.splitlines()[0]
    hits = json.loads(run("search", "CAP-CORE-x", "--mode", "lexical", "--format", "json").stdout)["hits"]
    assert hits[0]["id"] == "CAP-CORE-x" and hits[0]["status"] == "active"
    assert {path: path.read_bytes() for path in workspace.rglob("*") if path.is_file()} == files
