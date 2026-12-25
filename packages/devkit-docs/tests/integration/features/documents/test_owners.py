from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

from devkit_docs.base.errors import EntrypointsPathError
from devkit_docs.features.documents import Document, DocumentIndex
from devkit_docs.features.documents.usecases.owners import EntrypointOwnersUseCase, NamespaceScope, OwnersResult

CONFIG = (
    '[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n'
    '[[tool.docs.namespaces]]\nname = "web"\npath = "apps/web"\n'
)


def _doc(document_id: str, **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {document_id}\n{header}---\n"


def _ids(result: OwnersResult) -> dict[str, list[str]]:
    return {path: [document.id for document in documents] for path, documents in result.owners.items()}


@pytest.fixture
def owned(workspace: Path, write: Write) -> Path:
    write(
        "docs/behavior/capabilities/core/CAP-CORE-a.md",
        _doc("CAP-CORE-a", status="active", entrypoints="[src/a, src/cli.py]"),
    )
    write("docs/behavior/usecases/core/UC-b.md", _doc("UC-b", status="active", entrypoints="[src/a/b.py]"))
    write("docs/behavior/usecases/core/UC-c.md", _doc("UC-c", status="active"))
    write(
        "docs/behavior/capabilities/core/CAP-CORE-old.md", _doc("CAP-CORE-old", status="retired", entrypoints="[src/a]")
    )
    return workspace


@pytest.mark.contract("CAP-DOCS-document-lookup#entrypoint-owner-query")
def test_owners_per_path_and_uncovered_paths(owned: Path) -> None:
    result = EntrypointOwnersUseCase().execute(owned, ["src/a/b.py", "src/ab", "src/cli.py", "src", "src/other.py"])
    assert _ids(result) == {
        "src/a/b.py": ["CAP-CORE-a", "UC-b"],
        "src/ab": [],
        "src/cli.py": ["CAP-CORE-a"],
        "src": ["CAP-CORE-a", "UC-b"],
        "src/other.py": [],
    }
    assert list(result.owners) == ["src/a/b.py", "src/ab", "src/cli.py", "src", "src/other.py"]
    assert result.uncovered == ["src/ab", "src/other.py"]
    assert result.notices == []


def test_historical_documents_are_no_owners(owned: Path, write: Write) -> None:
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", status="completed", entrypoints="[src/z.py]"))
    result = EntrypointOwnersUseCase().execute(owned, ["src/a/x.py", "src/z.py"])
    assert _ids(result) == {"src/a/x.py": ["CAP-CORE-a"], "src/z.py": []}
    assert result.uncovered == ["src/z.py"]


def test_index_problems_are_notices(owned: Path, write: Write) -> None:
    write("docs/bad.md", "---\nid: [x]\n---\n")
    result = EntrypointOwnersUseCase().execute(owned, ["src/cli.py"])
    assert _ids(result) == {"src/cli.py": ["CAP-CORE-a"]}
    assert [notice.code for notice in result.notices] == ["DOCS_DOCUMENT_INVALID"]


@pytest.mark.parametrize("invalid", ["/src/a", "src/*.py", "../src", "src/../a"])
def test_invalid_paths_raise_before_reading(owned: Path, invalid: str) -> None:
    with pytest.raises(EntrypointsPathError):
        EntrypointOwnersUseCase().execute(owned, ["src/a", invalid])


def test_namespace_selection(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> None:
    write(".devkit/config.toml", CONFIG)
    write("docs/behavior/capabilities/core/CAP-CORE-g.md", _doc("CAP-CORE-g", status="active", entrypoints="[lib]"))
    write(
        "docs/packages/api/behavior/capabilities/CAP-API-a.md", _doc("CAP-API-a", status="active", entrypoints="[lib]")
    )
    write(
        "docs/packages/web/behavior/capabilities/CAP-WEB-a.md", _doc("CAP-WEB-a", status="active", entrypoints="[lib]")
    )
    owners = EntrypointOwnersUseCase()
    assert _ids(owners.execute(workspace, ["lib/x.py"], namespace="api")) == {"lib/x.py": ["CAP-API-a", "CAP-CORE-g"]}
    assert _ids(owners.execute(workspace, ["lib/x.py"], namespace="global")) == {"lib/x.py": ["CAP-CORE-g"]}
    assert _ids(owners.execute(workspace, ["lib/x.py"], all_namespaces=True)) == {
        "lib/x.py": ["CAP-API-a", "CAP-CORE-g", "CAP-WEB-a"]
    }
    (workspace / "apps/web").mkdir(parents=True)
    monkeypatch.chdir(workspace / "apps/web")
    assert _ids(owners.execute(workspace, ["lib/x.py"])) == {"lib/x.py": ["CAP-CORE-g", "CAP-WEB-a"]}


def test_list_file_selects_the_owners(owned: Path) -> None:
    for path in ("src/a/b.py", "src/ab", "src", "src/cli.py"):
        listed = CliRunner().invoke(devkit_cli, ["docs", "list", "--file", path, "--format", "json", "-w", str(owned)])
        assert listed.exit_code == 0
        documents = json.loads(listed.stdout)["documents"]
        expected = EntrypointOwnersUseCase().execute(owned, [path]).owners[path]
        assert [document["id"] for document in documents] == [document.id for document in expected], path


def _listed(root: Path, *options: str) -> list[str]:
    listed = CliRunner().invoke(devkit_cli, ["docs", "list", *options, "--format", "json", "-n", "0", "-w", str(root)])
    assert listed.exit_code == 0, listed.output
    return [document["id"] for document in json.loads(listed.stdout)["documents"]]


@pytest.mark.contract("CAP-DOCS-document-lookup#entrypoint-owner-query")
def test_list_file_calls_the_owner_use_case(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> None:
    write(".devkit/config.toml", CONFIG)
    write("docs/behavior/capabilities/core/CAP-CORE-g.md", _doc("CAP-CORE-g", status="active", entrypoints="[lib]"))
    write(
        "docs/packages/api/behavior/capabilities/CAP-API-a.md",
        _doc("CAP-API-a", status="active", entrypoints="[lib/x.py]"),
    )
    write(
        "docs/packages/web/behavior/capabilities/CAP-WEB-a.md",
        _doc("CAP-WEB-a", status="active", entrypoints="[lib, app]"),
    )
    write(
        "docs/behavior/capabilities/core/CAP-CORE-old.md", _doc("CAP-CORE-old", status="retired", entrypoints="[lib]")
    )
    select = EntrypointOwnersUseCase.select
    calls: list[tuple[list[str], bool]] = []

    def spy(
        index: DocumentIndex, scope: NamespaceScope, paths: Iterable[str], historical: bool = False
    ) -> dict[str, list[Document]]:
        requested = list(paths)
        calls.append((requested, historical))
        return select(index, scope, requested, historical)

    monkeypatch.setattr(EntrypointOwnersUseCase, "select", staticmethod(spy))
    owners = EntrypointOwnersUseCase()
    for path in ("lib/x.py", "lib", "app/y.py", "src"):
        for namespace, every in ((None, False), ("api", False), ("global", False), (None, True)):
            options = NamespaceScope.args(namespace, every)
            calls.clear()
            expected = [document.id for document in owners.execute(workspace, [path], namespace, every).owners[path]]
            assert calls == [([path], False)]
            calls.clear()
            assert _listed(workspace, "--file", path, *options) == expected, (path, options)
            assert calls == [([path], True)], (path, options)
    # ``--history`` and ``--status`` decide the visibility of a historical owner, as for every other filter.
    assert _listed(workspace, "--file", "lib/x.py", "--namespace", "global", "--history") == [
        "CAP-CORE-g",
        "CAP-CORE-old",
    ]
    assert _listed(workspace, "--file", "lib/x.py", "--namespace", "global", "--status", "retired") == ["CAP-CORE-old"]
