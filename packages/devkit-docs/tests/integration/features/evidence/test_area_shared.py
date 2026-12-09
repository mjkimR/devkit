"""The shared area surface of ``devkit_docs.features.evidence.usecases.area`` (``SPEC-viewer-area-status-view`` AC-01,
AC-03 and AC-04 at the use case): ``AreaRollup.to_dict`` is the CLI JSON object, ``area_names`` is the list the
``DOCS_AREA_UNKNOWN`` fix names, ``AreaListUseCase`` reads every namespace without the current directory, and
``read_only`` never writes the parse memo. Blocker providers are stubs."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.adapters.cli import render_json
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install
from docs_support.blockers import BLOCKERS_GROUP, blocker, reporting
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories import index as index_module
from devkit_docs.features.evidence.usecases.area import AreaListUseCase, AreaRollupUseCase, area_names

X = "docs/capabilities/a/CAP-A-x.md"
MEMO = ".devkit/transient/docs/document-index.json"
KEYS = {"area", "summary", "capabilities", "documents", "decisions", "operations", "blockers", "remarks", "notices"}
SUMMARY_KEYS = {
    "caps",
    "active",
    "planned",
    "rules",
    "planned_rules",
    "partial_rules",
    "docs",
    "adrs",
    "ops",
    "blockers",
    "remarks",
    "drifted",
}
NAMESPACES = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'


def _doc(document_id: str, status: str = "active", header: str = "", body: str = "") -> str:
    return f"---\nid: {document_id}\ntitle: T\nsummary: S.\nstatus: {status}\n{header}---\n# [{document_id}] T\n{body}"


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write(X, _doc("CAP-A-x", header="area: a\n", body="\n## 3. Rules\n\n1. **First**: the first rule.\n"))
    write("docs/usecases/a/UC-a-u.md", _doc("UC-a-u", header="area: a\n"))
    write("docs/decisions/ADR-d.md", _doc("ADR-d", "accepted", body="\nBuilds on `CAP-A-x`.\n"))
    write("docs/operations/OPS-o.md", _doc("OPS-o", body="\nRuns `CAP-A-x`.\n"))
    return workspace


@pytest.fixture
def mixed(project: Path, write: Write) -> Path:
    """Areas in mixed case, one only on a terminal-status document and one only in a package namespace."""
    write("docs/capabilities/beta/CAP-B-y.md", _doc("CAP-B-y", header="area: Beta\n"))
    write("docs/capabilities/c/CAP-C-z.md", _doc("CAP-C-z", header="area: c\n"))
    write("docs/capabilities/old/CAP-OLD-r.md", _doc("CAP-OLD-r", "retired", header="area: Old\n"))
    write(".devkit/config.toml", NAMESPACES)
    write("docs/packages/pkg/capabilities/p/CAP-P-p.md", _doc("CAP-P-p", header="area: Pkg\n"))
    return project


@pytest.fixture
def transient(project: Path) -> Iterator[Path]:
    """The project with ``.devkit/transient/``, each load starting like a new process (no in-process parse results)."""
    (project / ".devkit/transient").mkdir()
    index_module._parsed.clear()
    yield project
    index_module._parsed.clear()


@pytest.fixture
def no_process(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("a subprocess started")

    monkeypatch.setattr(subprocess, "Popen", refuse)


def _area(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "area", *args, "-w", str(project)])


@pytest.mark.parametrize("blockers", [False, True])
def test_cli_json_is_the_rollup_object_with_pinned_key_sets(
    project: Path, monkeypatch: pytest.MonkeyPatch, blockers: bool
) -> None:
    install(monkeypatch, group=BLOCKERS_GROUP, spec=reporting(blocker("B1", "problem", "Held", "q/spec.md", X)))
    flags = ["--blockers"] if blockers else []
    result = _area(project, "a", *flags, "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert set(data) == KEYS and set(data["summary"]) == SUMMARY_KEYS
    assert (data["blockers"] is None) is not blockers
    rollup = AreaRollupUseCase().execute(project, "a", blockers=blockers)
    assert result.stdout == render_json(rollup.to_dict()) + "\n"


def test_area_names_keep_case_sort_case_insensitively_and_match_the_unknown_fix(mixed: Path) -> None:
    index = DocumentIndex.load(mixed)
    names = area_names(index.documents)
    assert names == ["a", "Beta", "c", "Old", "Pkg"]
    unknown = _area(mixed, "zz", "--all-namespaces")
    assert unknown.exit_code == 2 and "(DOCS_AREA_UNKNOWN)" in unknown.stderr
    assert f"areas the selected documents carry: {', '.join(names)}" in unknown.stderr


def test_area_list_reads_every_namespace_regardless_of_the_current_directory(
    mixed: Path, monkeypatch: pytest.MonkeyPatch, no_process: None
) -> None:
    package = mixed / "packages" / "pkg"
    package.mkdir(parents=True)
    monkeypatch.chdir(package)
    assert AreaListUseCase().execute(mixed, all_namespaces=True) == ["a", "Beta", "c", "Old", "Pkg"]
    assert AreaListUseCase().execute(mixed, namespace="global") == ["a", "Beta", "c", "Old"]
    assert AreaRollupUseCase().execute(mixed, "pkg", all_namespaces=True).area == "Pkg"


def test_read_only_never_creates_the_memo(transient: Path, no_process: None) -> None:
    project = transient
    memo = project / MEMO
    assert AreaListUseCase().execute(project, all_namespaces=True, read_only=True) == ["a"]
    rollup = AreaRollupUseCase().execute(project, "a", all_namespaces=True, read_only=True)
    assert rollup.summary["caps"] == 1 and rollup.summary["adrs"] == 1 and rollup.summary["ops"] == 1
    assert not memo.exists()
    AreaRollupUseCase().execute(project, "a")
    assert memo.is_file()


def test_read_only_leaves_a_stale_memo_unchanged(transient: Path, write: Write, no_process: None) -> None:
    project = transient
    memo = project / MEMO
    AreaListUseCase().execute(project)
    before = memo.read_bytes()
    write("docs/usecases/a/UC-a-u.md", _doc("UC-a-u", header="area: A2\n"))
    assert AreaListUseCase().execute(project, all_namespaces=True, read_only=True) == ["a", "A2"]
    assert AreaRollupUseCase().execute(project, "a2", all_namespaces=True, read_only=True).area == "A2"
    assert memo.read_bytes() == before
    index_module._parsed.clear()
    AreaListUseCase().execute(project)
    assert memo.read_bytes() != before
