"""The HEAD projection is optional, worktree-local and replaced as a complete generation."""

from __future__ import annotations

import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import pytest
from coresupport.git import git

from devkit_docs.features.documents.models.graph import Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.repositories import graph_cache, memo

_CACHE = ".devkit/transient/docs/document-graph.json"
_FULL = View(history=True)
_EMPTY = Graph(_FULL, (), ())


@pytest.fixture
def root(workspace: Path) -> Path:
    git(workspace, "init", "-q", "-b", "main")
    (workspace / ".devkit/.gitignore").write_text("/transient/\n", encoding="utf-8")
    (workspace / ".devkit/transient").mkdir()
    return workspace.resolve()


@pytest.fixture
def graph() -> Graph:
    source = Node("PADR-a", "docs/a.md", "proposed", False, "global")
    old = Node("ADR-b", "docs/b.md", "accepted", True, "api")
    replacement = Edge(
        source,
        old,
        "SUPERSEDES",
        "docs/a.md:10:0",
        "supersedes",
        "ADR-old",
        2,
        4,
        10,
        17,
        scope="partial",
        statement="Replace π",
        statement_line=9,
        proposed=True,
    )
    missing = Edge(
        source,
        Unresolved("CAP-X-missing", "ambiguous"),
        "REFERENCES",
        "docs/a.md:90:1",
        "body",
        "CAP-X-missing",
        12,
        3,
        90,
        107,
        source_rule="rule",
        fragment="one",
    )
    return Graph(_FULL, (source, old), (replacement, missing, replace(missing, occurrence="docs/a.md:120:2")))


def test_read_only_miss_then_exact_round_trip(root: Path, graph: Graph) -> None:
    path = root / _CACHE
    assert graph_cache.load(root, "head") is None
    assert not path.parent.exists()
    assert graph_cache.save(root, "head", graph)
    assert list(path.parent.iterdir()) == [path]
    assert graph_cache.load(root, "head") == graph
    assert graph_cache.load(root, "next") is None
    for view in (View(), View("api", history=True)):
        assert not graph_cache.save(root, "next", replace(graph, view=view))
    assert graph_cache.load(root, "head") == graph
    moved = root.rename(root.with_name("moved"))
    assert graph_cache.load(moved, "head") is None


def test_invalidate_schema_and_extractor(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert graph_cache.save(root, "head", _EMPTY)
    with monkeypatch.context() as patch:
        patch.setattr(graph_cache, "SCHEMA", graph_cache.SCHEMA + 1)
        assert graph_cache.load(root, "head") is None
    monkeypatch.setattr(memo, "fingerprint", lambda: "another extractor")
    assert graph_cache.load(root, "head") is None
    monkeypatch.setattr(memo, "fingerprint", lambda: None)
    assert graph_cache.load(root, "head") is None
    assert not graph_cache.save(root, "head", _EMPTY)


@pytest.mark.parametrize("damaged", [b"{", b"[]", b"\xff", b"[" * 5000])
def test_unreadable_generation_survives_read_until_refresh(root: Path, damaged: bytes) -> None:
    path = root / _CACHE
    path.parent.mkdir()
    path.write_bytes(damaged)
    assert graph_cache.load(root, "head") is None and path.read_bytes() == damaged
    assert graph_cache.save(root, "head", _EMPTY)
    assert graph_cache.load(root, "head") == _EMPTY


def test_checksum_binds_identity_and_all_evidence(root: Path, graph: Graph) -> None:
    path = root / _CACHE
    assert graph_cache.save(root, "head", graph)
    original = path.read_bytes()
    path.write_bytes(original.replace(b"head", b"next"))
    assert graph_cache.load(root, "next") is None
    path.write_bytes(original.replace(b"partial", b"whole"))
    assert graph_cache.load(root, "head") is None


@pytest.mark.parametrize(("field", "invalid"), [("line", True), ("target", "missing.md"), ("relation", "unknown")])
def test_malformed_record_with_matching_checksum_is_a_miss(
    root: Path, graph: Graph, field: str, invalid: object
) -> None:
    assert graph_cache.save(root, "head", graph)
    path = root / _CACHE
    data = json.loads(path.read_bytes())
    data["payload"]["edges"][0][field] = invalid
    payload = json.dumps(data["payload"], sort_keys=True, separators=(",", ":")).encode("ascii")
    data["checksum"] = hashlib.sha256(payload).hexdigest()
    path.write_text(json.dumps(data), encoding="ascii")
    assert graph_cache.load(root, "head") is None


def test_no_storage_without_existing_ignored_transient(root: Path) -> None:
    transient = root / ".devkit/transient"
    transient.rmdir()
    assert not graph_cache.save(root, "head", _EMPTY)
    assert not transient.exists()
    transient.mkdir()
    (root / ".devkit/.gitignore").unlink()
    assert not graph_cache.save(root, "head", _EMPTY)
    assert not (root / _CACHE).parent.exists()


@pytest.mark.parametrize("component", [".devkit", ".devkit/transient", ".devkit/transient/docs", _CACHE])
def test_refuse_symlinks_for_both_read_and_write(root: Path, component: str) -> None:
    assert graph_cache.save(root, "head", _EMPTY)
    path = root / component
    moved = path.rename(root / "elsewhere")
    path.symlink_to(moved, target_is_directory=moved.is_dir())
    before = (root / _CACHE).read_bytes()
    assert graph_cache.load(root, "head") is None
    assert not graph_cache.save(root, "next", _EMPTY)
    assert path.is_symlink() and (root / _CACHE).read_bytes() == before


def test_tracked_cache_never_replaced_even_under_another_index(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert graph_cache.save(root, "head", _EMPTY)
    git(root, "add", "-f", _CACHE)
    before = (root / _CACHE).read_bytes()
    for index in ("index", "temporary"):
        monkeypatch.setenv("GIT_INDEX_FILE", str(root / ".git" / index))
        assert graph_cache.load(root, "head") is None
        assert not graph_cache.save(root, "next", _EMPTY)
        assert (root / _CACHE).read_bytes() == before


def test_interrupted_replacement_keeps_previous_generation(
    root: Path, graph: Graph, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert graph_cache.save(root, "old", graph)
    path = root / _CACHE
    before = path.read_bytes()

    def interrupt(temporary: Path, target: Path) -> None:
        assert temporary.parent == target.parent == path.parent
        assert temporary.read_bytes() and target == path
        raise InterruptedError

    monkeypatch.setattr(os, "replace", interrupt)
    assert not graph_cache.save(root, "next", _EMPTY)
    assert list(path.parent.iterdir()) == [path] and path.read_bytes() == before
    assert graph_cache.load(root, "old") == graph


def test_readers_across_publication_see_complete_generations(
    root: Path, graph: Graph, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert graph_cache.save(root, "old", graph)
    publish = os.replace

    def concurrent_read(temporary: Path, target: Path) -> None:
        with target.open("rb") as held, ThreadPoolExecutor(max_workers=1) as readers:
            assert readers.submit(graph_cache.load, root, "old").result() == graph
            publish(temporary, target)
            assert readers.submit(graph_cache.load, root, "next").result() == _EMPTY
            assert json.load(held)["payload"]["key"]["identity"] == "old"

    monkeypatch.setattr(os, "replace", concurrent_read)
    assert graph_cache.save(root, "next", _EMPTY)
    assert graph_cache.load(root, "old") is None
