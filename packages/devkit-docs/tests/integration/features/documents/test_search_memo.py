"""Batch document search shares one load and leaves even a writable parse memo untouched."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from devkit_dist.features.search import ModelInvalidError, SearchIndex
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories import index, memo
from devkit_docs.features.documents.usecases import search

MEMO = ".devkit/transient/docs/document-index.json"
GUIDE = "docs/behavior/usecases/core/UC-guide.md"


@pytest.fixture
def project(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(index, "_parsed", {})
    (workspace / ".devkit/transient").mkdir()
    write(GUIDE, "---\nid: UC-guide\nsummary: Sprite trim\n---\n")
    write("docs/other.md", "---\nid: UC-other\nsummary: Audio\n---\n")
    return workspace


def _transient(root: Path) -> dict[Path, tuple[int, int, bytes]]:
    directory = root / ".devkit/transient"
    return {
        path: (path.stat().st_ino, path.stat().st_mtime_ns, path.read_bytes() if path.is_file() else b"")
        for path in (directory, *directory.rglob("*"))
    }


def _batch(root: Path, query: str, extra: str, *options: str, mode: str = "lexical", code: int = 0) -> dict[str, Any]:
    args = ["docs", "search", query, "--query", extra, "--mode", mode, "--format", "json", "-w", str(root), *options]
    before = _transient(root)
    # Observe the writer before it can even open its temporary file.
    with (
        patch.object(memo, "atomic_write_bytes", wraps=memo.atomic_write_bytes) as writer,
        patch.object(DocumentIndex, "load", wraps=DocumentIndex.load) as load,
    ):
        result = CliRunner().invoke(devkit_cli, args)
    assert result.exit_code == code, result.output
    writer.assert_not_called()
    assert _transient(root) == before
    load.assert_called_once()
    assert callable(load.call_args.kwargs["read"])
    return json.loads(result.stdout)


@pytest.fixture(params=["absent", "invalid", "stale"])
def prepared(project: Path, request: pytest.FixtureRequest, write: Write) -> Path:
    if request.param == "invalid":
        write(MEMO, "{invalid")
    elif request.param == "stale":
        DocumentIndex.load(project)
        assert (project / MEMO).is_file()
        write(GUIDE, "---\nid: UC-update\nsummary: Sprite trim\n---\n")
        index._parsed.clear()
    return project


@pytest.mark.contract("CAP-DOCS-document-model#memo-writes")
@pytest.mark.parametrize("query,extra", [("sprite", "trim"), ("sprite", " sprite "), ("unknown", "absent")])
def test_batch_never_writes_even_for_duplicates_and_no_hits(prepared: Path, query: str, extra: str) -> None:
    result = _batch(prepared, query, extra)
    assert result["mode"] == "lexical"
    assert result["notices"] == []
    assert [hit["path"] for hit in result["hits"]] == ([GUIDE] if query == "sprite" else [])


@pytest.mark.contract("CAP-DOCS-document-model#memo-writes")
def test_batch_glossary_error_leaves_memo_untouched(prepared: Path, write: Write) -> None:
    write(search.GLOSSARY_PATH, "terms: invalid\n")
    result = _batch(prepared, "sprite", "UC-guide", code=2)
    assert result["error"]["code"] == "DOCS_GLOSSARY_INVALID"
    assert "hits" not in result


@pytest.mark.contract("CAP-DOCS-document-model#memo-writes", "CAP-DOCS-document-search#modes")
def test_batch_model_error_returns_no_partial_list(prepared: Path) -> None:
    with patch("devkit_dist.features.search.services.index.load_embedder", side_effect=ModelInvalidError("broken")):
        result = _batch(prepared, "sprite", "UC-other", mode="hybrid", code=2)
    assert result["error"]["code"] == "SEARCH_MODEL_INVALID"
    assert "hits" not in result


@pytest.mark.contract("CAP-DOCS-document-model#memo-writes")
def test_batch_invalid_utf8_warns_and_strict_keeps_the_results(project: Path, write: Write) -> None:
    write(GUIDE, "---\nid: UC-guide\ntitle: 스프라이트\nsummary: Sprite trim\n---\n")
    (project / "docs/bad.md").write_bytes(b"---\nid: UC-bad\n---\nsprite\xff")
    result = _batch(project, "missing", "trim")
    assert [hit["id"] for hit in result["hits"]] == ["UC-guide"]
    assert result["hits"][0]["title"] == "스프라이트"
    (notice,) = result["notices"]
    assert notice["code"] == "DOCS_DOCUMENT_INVALID"
    assert notice["advisory"]["target_files"] == ["docs/bad.md"]
    assert _batch(project, "missing", "trim", "--strict", code=1) == result


@pytest.mark.contract("CAP-DOCS-document-model#built-per-load", "CAP-DOCS-document-model#memo-writes")
def test_batch_after_edit_matches_fresh_build_and_positional_search_still_writes(project: Path, write: Write) -> None:
    args = ["docs", "search", "sprite", "--mode", "lexical", "-w", str(project)]
    assert CliRunner().invoke(devkit_cli, args).exit_code == 0
    stored = (project / MEMO).read_bytes()
    assert GUIDE in json.loads(stored)["entries"]
    assert {hit["id"] for hit in _batch(project, "sprite", "audio")["hits"]} == {"UC-guide", "UC-other"}

    write(GUIDE, "---\nid: UC-update\nsummary: Audio\n---\n")
    updated = _batch(project, "sprite", "audio")
    assert {hit["id"] for hit in updated["hits"]} == {"UC-update", "UC-other"}
    assert (project / MEMO).read_bytes() == stored
    index._parsed.clear()
    with patch.object(memo.ParseMemo, "open", return_value=None):
        assert _batch(project, "sprite", "audio") == updated

    assert CliRunner().invoke(devkit_cli, args).exit_code == 0
    assert (project / MEMO).read_bytes() != stored


@pytest.mark.parametrize("mode", ["lexical", "hybrid"])
def test_one_search_index_and_at_most_one_corpus_encoding(project: Path, mode: str) -> None:
    calls: list[list[str]] = []

    def encode(texts: list[str]) -> object:
        import numpy as np

        calls.append(texts)
        return np.zeros((len(texts), 2))

    with (
        patch.object(search, "SearchIndex", wraps=SearchIndex) as ranking,
        patch("devkit_dist.features.search.services.index.load_embedder") as load_model,
    ):
        load_model.return_value.encode.side_effect = encode
        result = _batch(project, "sprite", "audio", "--query", "trim", mode=mode)
    ranking.assert_called_once()
    assert result["mode"] == mode
    assert {hit["id"] for hit in result["hits"]} == {"UC-guide", "UC-other"}
    if mode == "lexical":
        load_model.assert_not_called()
        assert not calls
    else:
        load_model.assert_called_once()
        assert calls == [["UC-guide\nSprite trim", "UC-other\nAudio"], ["sprite"], ["audio"], ["trim"]]
