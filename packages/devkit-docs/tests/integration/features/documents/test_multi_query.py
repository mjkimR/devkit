"""Document policy and output for independent search formulations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli
from devkit_dist.features.search import (
    ModelInvalidError,
    ModelNotFoundError,
    SearchError,
    SearchExtraMissingError,
    SearchIndex,
)
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.usecases import search

GLOSSARY = "docs/reference/background/glossary.yaml"


@pytest.fixture
def corpus(workspace: Path, write: Write) -> Path:
    # Equal document lengths give complete BM25 rankings [A, B] and [C, B].
    for key, body in (("a", "alpha alpha"), ("b", "alpha beta"), ("c", "beta beta")):
        alias = "aliases: [UC-legacy]\n" if key == "c" else ""
        write(
            f"docs/behavior/usecases/core/UC-{key}.md",
            f"---\nid: UC-{key}\nstatus: active\n{alias}---\n{body}\n",
        )
    return workspace


def _invoke(root: Path, *args: str, mode: str = "lexical") -> Result:
    return CliRunner().invoke(cli, ["docs", "search", "-w", str(root), "--mode", mode, *args])


def _payload(root: Path, *args: str) -> dict[str, Any]:
    result = _invoke(root, *args, "--format", "json")
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)


@pytest.mark.contract("CAP-DOCS-document-search#query")
@pytest.mark.parametrize(
    ("args", "target"),
    [
        ((" ", "--query", "valid"), "QUERY"),
        (("valid", "--query", "other", "--query", "\t"), "--query"),
        (("valid", "--query", "other", "--limit", "-1"), "--limit"),
    ],
)
def test_invalid_members_and_limit_fail_before_document_load(
    workspace: Path, args: tuple[str, ...], target: str
) -> None:
    with patch.object(DocumentIndex, "load") as load:
        text = _invoke(workspace, *args)
        result = _invoke(workspace, *args, "--format", "json")
        load.assert_not_called()
    assert text.exit_code == result.exit_code == 2
    assert not text.stdout and f"[TARGET] {target}" in text.stderr
    payload = json.loads(result.stdout)
    assert "hits" not in payload
    assert payload["error"]["code"] == "ARGUMENT_INVALID"
    assert payload["error"]["advisory"]["target_files"] == [target]


@pytest.mark.parametrize(("query", "extras"), [("alpha", "beta"), ("alpha", ["beta", " "]), (" ", ["alpha"])])
def test_library_rejects_invalid_members_before_ranking(workspace: Path, query: str, extras: str | list[str]) -> None:
    with patch.object(SearchIndex, "search_many") as rank, pytest.raises(ValueError):
        search.search_documents(DocumentIndex(workspace), query, extra_queries=extras)
    rank.assert_not_called()


@pytest.mark.contract("CAP-DOCS-document-search#limit")
def test_combines_full_rankings_then_limits_results_and_evidence(corpus: Path) -> None:
    args = ("alpha", "--query", "beta")
    full = _payload(corpus, *args, "-n", "0", "--explain")
    assert [hit["id"] for hit in full["hits"]] == ["UC-b", "UC-a", "UC-c"]
    assert [hit["score"] for hit in full["hits"]] == pytest.approx([2 / 3, 0.5, 0.5])
    first = full["hits"][0]
    assert first["pins"] == []
    assert first["contributions"] == [{"ordinal": 1, "rank": 2}, {"ordinal": 2, "rank": 2}]
    assert _payload(corpus, *args, "-n", "1", "--explain")["hits"] == [first]
    compact = _payload(corpus, *args)
    assert compact["queries"] == full["queries"]
    assert all("pins" not in hit and "contributions" not in hit for hit in compact["hits"])
    lines = _invoke(corpus, *args).stdout.splitlines()
    assert lines[0] == "[SEARCH: query=alpha mode=lexical count=3 queries=2]"
    assert len(lines) == 4
    header, query, extra, hit, *evidence = _invoke(corpus, *args, "-n", "1", "--explain").stdout.splitlines()
    assert header == "[SEARCH: query=alpha mode=lexical count=1]"
    assert query == "[QUERY: ordinal=1 query=alpha expanded=alpha vote=1]"
    assert extra == "[QUERY: ordinal=2 query=beta expanded=beta vote=2]"
    assert hit.startswith("[HIT: UC-b score=0.6667 pinned=no ")
    assert evidence == ["[CONTRIBUTION: ordinal=1 rank=2]", "[CONTRIBUTION: ordinal=2 rank=2]"]


@pytest.mark.contract("CAP-DOCS-document-search#glossary-expansion")
def test_duplicate_spellings_and_expansions_keep_first_vote_and_original_ordinals(corpus: Path, write: Write) -> None:
    write(GLOSSARY, "terms: [{primary: alpha, synonyms: [bridge]}]\n")
    single = _payload(corpus, "alpha", "--explain")
    assert "queries" not in single
    assert single["hits"][0]["id"] == "UC-a"
    assert single["hits"][0]["contributions"] == [{"ordinal": 1, "rank": 1}]
    args = (" alpha ", "--query", "alpha", "--query", "alpha bridge", "--explain")
    duplicates = _payload(corpus, *args)
    assert duplicates["hits"] == single["hits"]
    assert duplicates["query"] == " alpha " and duplicates["expanded"] == "alpha bridge"
    assert duplicates["queries"] == [
        {"query": original, "expanded": "alpha bridge", "vote": 1} for original in (" alpha ", "alpha", "alpha bridge")
    ]
    with (
        patch.object(search, "expand_query", wraps=search.expand_query) as expand,
        patch.object(SearchIndex, "search_many", autospec=True, side_effect=SearchIndex.search_many) as rank,
    ):
        combined = _payload(corpus, *args, "--query", "beta")
    assert [call.args[0] for call in expand.call_args_list] == ["alpha", "alpha bridge", "beta"]
    assert rank.call_count == 1 and rank.call_args.args[1] == ["alpha bridge", "beta"]
    assert combined["hits"][0]["id"] == "UC-b"
    assert combined["hits"][0]["contributions"] == [{"ordinal": 1, "rank": 2}, {"ordinal": 4, "rank": 2}]
    assert _payload(corpus, "alpha", "--query", "Alpha")["queries"][1]["vote"] == 2
    assert _payload(corpus, " alpha ")["expanded"] == " alpha  bridge"


@pytest.mark.contract("CAP-DOCS-document-search#pinning")
def test_pin_order_duplicate_reasons_and_rank_evidence(corpus: Path) -> None:
    args = ("UC-c", "--query", "uc-a", "--query", "UC-legacy", "--query", " UC-c ", "--explain")
    hits = _payload(corpus, *args, "--limit", "0")["hits"]
    assert [hit["id"] for hit in hits] == ["UC-c", "UC-a", "UC-b"]
    assert _payload(corpus, *args, "--limit", "1")["hits"] == hits[:1]
    assert hits[0]["score"] is None and hits[0]["pinned"]
    assert hits[0]["pins"] == [
        {"ordinal": 1, "reason": "id"},
        {"ordinal": 3, "reason": "alias"},
        {"ordinal": 4, "reason": "id"},
    ]
    assert hits[1]["pins"] == [{"ordinal": 2, "reason": "id"}]
    assert hits[0]["contributions"][0] == {"ordinal": 1, "rank": 1}
    assert hits[2]["contributions"][0] == {"ordinal": 1, "rank": 3}
    assert _invoke(corpus, *args, "-n", "1").stdout.splitlines()[-3:] == [
        "[PIN: ordinal=1 reason=id]",
        "[PIN: ordinal=3 reason=alias]",
        "[PIN: ordinal=4 reason=id]",
    ]
    single = _invoke(corpus, "UC-c", "--explain", "-n", "1").stdout.splitlines()
    assert len(single) == 4 and single[-1] == "[PIN: ordinal=1 reason=id]"


@pytest.mark.contract("CAP-DOCS-document-search#pinning")
def test_same_filename_pins_by_path_without_ranking_and_shared_anchors_never_pin(workspace: Path, write: Write) -> None:
    for key in ("z", "a"):
        write(f"docs/{key}/shared.md", f"---\nid: UC-{key}\n---\n")
        write(f"docs/system/designs/core/DESIGN-{key}/design.md", f"---\nid: DESIGN-{key}\n---\n")
    hits = _payload(workspace, "SHARED.md", "--query", "design.md", "--query", "docs/z/shared.md", "--explain")["hits"]
    assert [hit["id"] for hit in hits[:2]] == ["UC-a", "UC-z"]
    assert hits[0]["contributions"] == []
    assert hits[0]["pins"] == [{"ordinal": 1, "reason": "filename"}]
    assert hits[1]["pins"] == [{"ordinal": 1, "reason": "filename"}, {"ordinal": 3, "reason": "path"}]
    assert {hit["id"] for hit in hits[2:] if not hit["pinned"]} == {"DESIGN-a", "DESIGN-z"}


@pytest.mark.contract("CAP-DOCS-document-search#glossary-expansion")
def test_glossary_synonym_can_rank_but_cannot_pin(corpus: Path, write: Write) -> None:
    write(GLOSSARY, "terms: [{primary: bridge, synonyms: [UC-c]}]\n")
    result = _payload(corpus, "absent", "--query", "bridge", "--explain")
    assert result["queries"][1]["expanded"] == "bridge UC-c"
    assert result["hits"][0]["id"] == "UC-c"
    assert all(not hit["pinned"] for hit in result["hits"])
    assert result["hits"][0]["contributions"] == [{"ordinal": 2, "rank": 1}]


@pytest.mark.contract("CAP-DOCS-document-search#candidates")
def test_kind_and_history_apply_before_pinning_and_ranking(corpus: Path, write: Write) -> None:
    write("specs/2026-10/20261001-done/spec.md", "---\nid: SPEC-done\nstatus: completed\n---\nalpha alpha alpha\n")
    args = ("SPEC-done", "--query", "alpha", "--query", "UC-a", "--explain")
    current = _payload(corpus, *args)["hits"]
    assert [hit["id"] for hit in current] == ["UC-a", "UC-b", "UC-c"]
    assert current[0]["contributions"][0] == {"ordinal": 2, "rank": 1}
    historical = _payload(corpus, *args, "--history")["hits"]
    assert historical[0]["id"] == "SPEC-done" and historical[0]["pinned"]
    assert _payload(corpus, *args, "--history", "--kind", "usecase")["hits"] == current
    assert _payload(corpus, *args, "--kind", "spec")["hits"] == []


@pytest.mark.contract("CAP-DOCS-document-search#glossary-expansion")
def test_namespace_filters_candidates_and_glossary_results_and_errors(workspace: Path, write: Write) -> None:
    write(
        ".devkit/config.toml",
        '[[tool.docs.namespaces]]\nname = "api"\npath = "apps/api"\n'
        '[[tool.docs.namespaces]]\nname = "web"\npath = "apps/web"\n',
    )
    write(GLOSSARY, "terms: [{primary: shared, synonyms: [globalterm]}]\n")
    write("docs/global.md", "---\nid: ADR-found\n---\nglobalterm\n")
    for name in ("api", "web"):
        write(f"docs/packages/{name}/local.md", f"---\nid: UC-{name}\n---\n{name}term\n")
        write(
            f"docs/packages/{name}/reference/background/glossary.yaml",
            f"terms: [{{primary: shared, synonyms: [{name}term]}}]\n",
        )
    args = ("UC-web", "--query", "shared", "--explain")
    api = _payload(workspace, *args, "--namespace", "api")
    assert api["queries"][1]["expanded"] == "shared globalterm apiterm"
    assert {hit["id"] for hit in api["hits"]} == {"ADR-found", "UC-api"}
    assert not any(hit["pinned"] for hit in api["hits"])
    all_docs = _payload(workspace, *args, "--all-namespaces")
    assert all_docs["queries"][1]["expanded"] == "shared globalterm apiterm webterm"
    assert all_docs["hits"][0]["id"] == "UC-web" and all_docs["hits"][0]["pinned"]
    path = "docs/packages/web/reference/background/glossary.yaml"
    write(path, "terms: invalid\n")
    assert _payload(workspace, *args, "--namespace", "api") == api
    result = _invoke(workspace, *args, "--namespace", "web", "--format", "json")
    payload = json.loads(result.stdout)
    assert result.exit_code == 2 and "hits" not in payload
    assert payload["error"]["code"] == "DOCS_GLOSSARY_INVALID"
    assert payload["error"]["advisory"]["target_files"] == [path]


@pytest.mark.contract("CAP-DOCS-document-search#modes")
@pytest.mark.parametrize("error", [SearchExtraMissingError, ModelNotFoundError, ModelInvalidError])
def test_model_failure_routes_never_return_partial_hits(corpus: Path, error: type[SearchError]) -> None:
    args = ("UC-c", "--query", "alpha", "--format", "json")
    with patch("devkit_dist.features.search.services.index.load_embedder", side_effect=error("unavailable")):
        for mode in ("auto", "dense", "hybrid"):
            result = _invoke(corpus, *args, mode=mode)
            payload = json.loads(result.stdout)
            if mode == "auto" and error is not ModelInvalidError:
                assert result.exit_code == 0 and payload["mode"] == "lexical"
                assert payload["hits"][0]["id"] == "UC-c"
            else:
                assert result.exit_code == 2 and "hits" not in payload
                assert payload["error"]["code"] == error.code


def test_empty_batch_result_and_strict_warnings(corpus: Path, write: Write) -> None:
    args = ("missing", "--query", "absent", "--explain")
    empty = _payload(corpus, *args)
    assert empty["mode"] == "lexical" and empty["hits"] == []
    write("docs/bad.md", "---\nid: [x]\n---\n")
    ordinary = _payload(corpus, *args)
    assert ordinary["notices"][0]["code"] == "DOCS_DOCUMENT_INVALID"
    strict = _invoke(corpus, *args, "--strict", "--format", "json")
    assert strict.exit_code == 1 and not strict.stderr and json.loads(strict.stdout) == ordinary
    text = _invoke(corpus, *args, "--strict")
    assert text.exit_code == 1 and "(DOCS_DOCUMENT_INVALID)" in text.stderr
    assert text.stdout.startswith("[SEARCH: query=missing mode=lexical count=0]")


@pytest.mark.parametrize("prefix", ["", "\n", "\n\n\n"])
def test_hybrid_promotes_a_matching_heading_before_voting(workspace: Path, write: Write, prefix: str) -> None:
    import numpy as np

    for key, text in (
        ("a", "sprite\n\ntrim"),
        ("z", prefix + "## Sprite\n\nTrim"),
    ):
        write(f"docs/{key}.md", f"---\nid: UC-{key}\ntitle: Example\n---\n{text}\n")
    index = DocumentIndex.load(workspace)
    with patch("devkit_dist.features.search.services.index.load_embedder") as load:
        load.return_value.encode.side_effect = lambda texts: np.ones((len(texts), 1))
        full = search.search_documents(index, "sprite trim")
        assert [h.document.id for h in full.hits] == ["UC-z", "UC-a"]
        assert full.hits[0].contributions[0].rank == 1
        pinned = search.search_documents(index, "UC-a", extra_queries=["sprite trim", "sprite trim"])
        assert [h.document.id for h in pinned.hits] == ["UC-a", "UC-z"]
        assert pinned.hits[0].pinned
        assert [c.ordinal for c in pinned.hits[1].contributions] == [1, 2]
        scoped = search.search_documents(index, "UC-a", accept=lambda d: d.id == "UC-z")
        assert [h.document.id for h in scoped.hits] == ["UC-z"]
