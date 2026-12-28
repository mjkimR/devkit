from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from devkit_dist.features.search import SearchExtraMissingError, SearchMode
from docs_support.types import Write

from devkit_docs.base.errors import GlossaryInvalidError
from devkit_docs.features.documents import DocumentIndex, Kind
from devkit_docs.features.documents.usecases.search import (
    DEFAULT_MIN_SIMILARITY,
    expand_query,
    load_glossary,
    search_documents,
)


def _doc(document_id: str, title: str, body: str = "", status: str = "active") -> str:
    return f"---\nid: {document_id}\ntitle: {title}\nstatus: {status}\n---\n{body}"


@pytest.fixture
def docs(workspace: Path, write: Write) -> Path:
    write(
        "docs/behavior/capabilities/core/CAP-CORE-search.md",
        _doc("CAP-CORE-search", "Document search", "Ranks documents.\n"),
    )
    write(
        "docs/behavior/usecases/core/UC-find-docs.md",
        _doc("UC-find-docs", "Find documents", "As an agent I look up specs.\n"),
    )
    write(
        "docs/direction/decisions/2026-10/20261001-cache.md",
        _doc("ADR-cache", "Cache derived data", "Vectors are cached.\n"),
    )
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", "Old search work", status="completed"))
    return workspace


def _ids(root: Path, query: str, **options: object) -> list[str]:
    result = search_documents(DocumentIndex.load(root), query, mode=SearchMode.LEXICAL, **options)  # type: ignore[arg-type]
    return [hit.document.id for hit in result.hits]


@pytest.mark.contract("CAP-DOCS-document-search#fields")
def test_lexical_ranking_uses_metadata_and_body(docs: Path) -> None:
    assert _ids(docs, "search documents") == ["CAP-CORE-search", "UC-find-docs"]
    assert _ids(docs, "vectors") == ["ADR-cache"]


@pytest.mark.contract("CAP-DOCS-document-search#pinning")
def test_exact_id_path_and_file_name_are_pinned_first(docs: Path) -> None:
    for query in ("ADR-cache", "adr-cache", "docs/direction/decisions/2026-10/20261001-cache.md", "20261001-cache.md"):
        result = search_documents(DocumentIndex.load(docs), query, mode=SearchMode.LEXICAL)
        assert result.hits[0].document.id == "ADR-cache" and result.hits[0].pinned and result.hits[0].score is None


@pytest.mark.contract("CAP-DOCS-document-search#candidates")
def test_kinds_history_and_limit(docs: Path) -> None:
    assert _ids(docs, "search", kinds={Kind.USECASE, Kind.CAPABILITY}) == ["CAP-CORE-search"]
    assert "SPEC-done" not in _ids(docs, "search work")
    assert "SPEC-done" in _ids(docs, "search work", history=True)


@pytest.mark.contract("CAP-DOCS-document-search#limit")
def test_feedback_of_a_completed_bundle_is_found_without_history(docs: Path, write: Write) -> None:
    # AC-02: feedback stays current after its bundle completes.
    write("specs/2026-10/20261001-done/feedback/slow.md", _doc("FB-slow", "Zanzibar sync blocks", status="open"))
    assert "FB-slow" in _ids(docs, "zanzibar")
    assert len(_ids(docs, "documents search", limit=1)) == 1


@pytest.mark.contract("CAP-DOCS-document-search#glossary-expansion")
def test_glossary_expands_the_query(docs: Path, write: Write) -> None:
    write("docs/reference/background/glossary.yaml", "terms:\n  - primary: cache\n    synonyms: [캐시, derived data]\n")
    glossary = load_glossary(docs)
    assert expand_query("캐시 정책", glossary) == "캐시 정책 cache derived data"
    assert expand_query("derived  DATA", glossary) == "derived  DATA cache 캐시"
    assert expand_query("data derived", glossary) == "data derived"  # a multi-word term matches in order
    assert _ids(docs, "캐시") == ["ADR-cache"]


@pytest.mark.contract("CAP-DOCS-document-search#glossary-expansion")
def test_glossary_terms_match_as_tokenized_words(docs: Path, write: Write) -> None:
    write(
        "docs/reference/background/glossary.yaml",
        "terms:\n  - primary: work-scope\n    synonyms: [café, scope_registry]\n",
    )
    glossary = load_glossary(docs)
    assert expand_query("Work Scope overlap", glossary) == "Work Scope overlap café scope_registry"
    assert expand_query("cafe", glossary) == "cafe work-scope scope_registry"
    assert expand_query("scope.registry", glossary) == "scope.registry work-scope café"
    assert expand_query("workscope", glossary) == "workscope"


@pytest.mark.contract("CAP-DOCS-document-search#glossary-expansion")
def test_glossary_terms_with_the_same_words_merge_their_clusters(docs: Path, write: Write) -> None:
    write(
        "docs/reference/background/glossary.yaml",
        "terms:\n  - primary: C++\n    synonyms: [cpp]\n  - primary: C#\n    synonyms: [csharp, cpp]\n",
    )
    glossary = load_glossary(docs)
    assert glossary[("c",)] == ["C++", "cpp", "C#", "csharp"]
    assert glossary[("cpp",)] == ["C++", "cpp", "C#", "csharp"]
    # C++ adds no words a query with C# lacks; both clusters' other terms are added.
    assert expand_query("C# rules", glossary) == "C# rules cpp csharp"
    assert expand_query("csharp", glossary) == "csharp C# cpp"


@pytest.mark.parametrize(
    "text", ["terms: x\n", "terms:\n  - synonyms: [a]\n", "terms:\n  - primary: a\n    synonyms: b\n", ": :\n"]
)
def test_malformed_glossary(docs: Path, write: Write, text: str) -> None:
    write("docs/reference/background/glossary.yaml", text)
    with pytest.raises(GlossaryInvalidError):
        load_glossary(docs)


def test_the_glossary_is_read_from_the_steering_directory_only(docs: Path, write: Write) -> None:
    write("docs/glossary.yaml", "terms:\n  - primary: cache\n    synonyms: [derived data]\n")
    assert load_glossary(docs) == {}
    write("docs/reference/background/glossary.yaml", "terms: x\n")
    with pytest.raises(GlossaryInvalidError) as raised:
        load_glossary(docs)
    error = raised.value
    assert "docs/reference/background/glossary.yaml" in str(error) and "docs/reference/background/glossary.yaml" in (
        error.fix or ""
    )
    assert tuple(error.target_files) == ("docs/reference/background/glossary.yaml",)


def _search(root: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "search", *args, "-w", str(root)])


@pytest.mark.parametrize("words", [("search documents.md",), ("search", "documents.md")])
@pytest.mark.contract("CAP-DOCS-document-search#query")
def test_positional_search_joins_words_and_preserves_output(docs: Path, write: Write, words: tuple[str, ...]) -> None:
    # AC-01: the file name pins a document with no lexical match ahead of two ranked hits.
    write("docs/search documents.md", _doc("ADR-pin", "Pinned"))
    write("docs/bad.md", "---\nid: [x]\n---\n")
    text = _search(docs, *words, "--mode", "lexical")
    assert text.exit_code == 0
    assert "(DOCS_DOCUMENT_INVALID)" in text.stderr
    assert "[TARGET] docs/bad.md" in text.stderr
    assert text.stdout == (
        '[SEARCH: query="search documents.md" mode=lexical count=3]\n'
        '[HIT: ADR-pin score=- pinned=yes kind=decision status=active path="docs/search documents.md" title=Pinned]\n'
        "[HIT: CAP-CORE-search score=2.4722 pinned=no kind=capability status=active"
        ' path=docs/behavior/capabilities/core/CAP-CORE-search.md title="Document search"]\n'
        "[HIT: UC-find-docs score=0.5458 pinned=no kind=usecase status=active"
        ' path=docs/behavior/usecases/core/UC-find-docs.md title="Find documents"]\n'
    )

    result = _search(docs, *words, "--mode", "lexical", "--format", "json")
    assert result.exit_code == 0 and not result.stderr
    payload = json.loads(result.stdout)
    (notice,) = payload.pop("notices")
    assert notice["code"] == "DOCS_DOCUMENT_INVALID"
    assert notice["advisory"]["target_files"] == ["docs/bad.md"]
    common = {"status": "active", "area": "", "summary": "", "namespace": "global"}
    assert payload == {
        "query": "search documents.md",
        "expanded": "search documents.md",
        "mode": "lexical",
        "namespace": None,
        "hits": [
            {
                **common,
                "id": "ADR-pin",
                "kind": "decision",
                "path": "docs/search documents.md",
                "title": "Pinned",
                "score": None,
                "pinned": True,
            },
            {
                **common,
                "id": "CAP-CORE-search",
                "kind": "capability",
                "path": "docs/behavior/capabilities/core/CAP-CORE-search.md",
                "title": "Document search",
                "score": pytest.approx(2.472209254089428),
                "pinned": False,
            },
            {
                **common,
                "id": "UC-find-docs",
                "kind": "usecase",
                "path": "docs/behavior/usecases/core/UC-find-docs.md",
                "title": "Find documents",
                "score": pytest.approx(0.545785181543264),
                "pinned": False,
            },
        ],
    }


def test_cli_text(docs: Path) -> None:
    result = _search(docs, "ADR-cache", "--mode", "lexical")
    lines = result.stdout.splitlines()
    assert result.exit_code == 0
    assert lines[0] == "[SEARCH: query=ADR-cache mode=lexical count=1]"
    assert lines[1] == (
        "[HIT: ADR-cache score=- pinned=yes kind=decision status=active"
        ' path=docs/direction/decisions/2026-10/20261001-cache.md title="Cache derived data"]'
    )


def test_cli_json_and_empty_result(docs: Path) -> None:
    payload = json.loads(_search(docs, "search", "--mode", "lexical", "--format", "json").stdout)
    assert payload["mode"] == "lexical" and payload["hits"][0]["id"] == "CAP-CORE-search"
    assert _search(docs, "zzz", "--mode", "lexical").stdout == "[SEARCH: query=zzz mode=lexical count=0]\n"


@pytest.mark.contract("CAP-DOCS-document-search#limit")
def test_cli_rejects_a_negative_limit(docs: Path) -> None:
    result = _search(docs, "search", "--limit", "-1")
    assert result.exit_code == 2 and "(ARGUMENT_INVALID)" in result.stderr


@pytest.mark.parametrize("words", [("",), ("   ",), ("", " ")])
@pytest.mark.contract("CAP-DOCS-document-search#query")
def test_cli_rejects_a_blank_query(docs: Path, words: tuple[str, ...]) -> None:
    # AC-01: an empty or whitespace-only query is refused before any search runs.
    result = _search(docs, *words, "--mode", "lexical")
    assert result.exit_code == 2 and "(ARGUMENT_INVALID)" in result.stderr
    lines = result.stderr.splitlines()
    assert any(line.startswith("[TARGET]") and "QUERY" in line for line in lines)
    assert any(line.startswith("[FIX]") for line in lines)
    assert "[SEARCH:" not in result.stdout


@pytest.mark.contract("CAP-DOCS-document-search#query")
def test_cli_rejects_a_blank_query_in_json(docs: Path) -> None:
    # AC-02: the JSON format reports the same error as one object.
    result = _search(docs, "  ", "--mode", "lexical", "--format", "json")
    assert result.exit_code == 2
    assert json.loads(result.stdout)["error"]["code"] == "ARGUMENT_INVALID"


def test_cli_keeps_a_non_blank_query(docs: Path) -> None:
    # AC-03: a non-blank query searches as before.
    result = _search(docs, "cache", "policy", "--mode", "lexical")
    assert result.exit_code == 0
    assert result.stdout.splitlines()[0].startswith('[SEARCH: query="cache policy" mode=lexical count=')


@pytest.mark.contract("CAP-DOCS-document-search#pinning")
def test_exact_alias_is_pinned_first(docs: Path, write: Write) -> None:
    write(
        "docs/direction/decisions/2026-10/20261001-cache.md",
        "---\nid: ADR-cache\ntitle: Cache\nstatus: active\naliases: [ADR-store]\n---\n",
    )
    result = search_documents(DocumentIndex.load(docs), "ADR-store", mode=SearchMode.LEXICAL)
    assert result.hits[0].document.id == "ADR-cache" and result.hits[0].pinned


_LOAD_EMBEDDER = "devkit_dist.features.search.services.index.load_embedder"


def _without_the_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    def load(name: str) -> object:
        raise SearchExtraMissingError("dense search needs the search extra")

    monkeypatch.setattr(_LOAD_EMBEDDER, load)


_SIMILARITY = {"near": 0.9, "close": 0.5, "far": 0.3}


class _Embedder:
    """Embeds by keyword: the query is (1, 0); a document's cosine similarity to it is set by its ID."""

    def encode(self, texts: list[str]) -> object:
        import numpy as np

        def vector(text: str) -> list[float]:
            for word, cosine in _SIMILARITY.items():
                if word in text:
                    return [cosine, (1 - cosine**2) ** 0.5]
            return [1.0, 0.0]

        return np.array([vector(text) for text in texts])


@pytest.mark.contract("CAP-DOCS-document-search#modes")
def test_auto_is_lexical_without_the_extra_and_explicit_dense_modes_fail(
    docs: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _without_the_extra(monkeypatch)
    auto = _search(docs, "search", "--format", "json")
    assert auto.exit_code == 0, auto.output
    assert json.loads(auto.stdout)["mode"] == "lexical"
    for mode in ("dense", "hybrid"):
        result = _search(docs, "search", "--mode", mode, "--format", "json")
        assert result.exit_code == 2
        assert json.loads(result.stdout)["error"]["code"] == "SEARCH_EXTRA_MISSING"


@pytest.mark.contract("CAP-DOCS-document-search#modes")
def test_auto_is_hybrid_with_the_extra_and_the_reported_mode_is_never_auto(
    docs: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_LOAD_EMBEDDER, lambda name: _Embedder())
    assert search_documents(DocumentIndex.load(docs), "search").mode is SearchMode.HYBRID
    for mode, reported in (("auto", "hybrid"), ("lexical", "lexical"), ("dense", "dense"), ("hybrid", "hybrid")):
        result = _search(docs, "search", "--mode", mode)
        assert result.exit_code == 0, result.output
        assert result.stdout.splitlines()[0].startswith(f"[SEARCH: query=search mode={reported} ")


@pytest.mark.contract("CAP-DOCS-document-search#similarity-floor")
def test_min_similarity_drops_the_dense_tail_with_a_035_default(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in ("near", "close", "far"):
        write(f"docs/behavior/capabilities/core/CAP-CORE-{name}.md", _doc(f"CAP-CORE-{name}", name.title()))
    monkeypatch.setattr(_LOAD_EMBEDDER, lambda name: _Embedder())
    assert DEFAULT_MIN_SIMILARITY == 0.35

    def ids(mode: str, *args: str) -> list[str]:
        result = _search(workspace, "query", "--mode", mode, *args, "--format", "json")
        assert result.exit_code == 0, result.output
        return [hit["id"] for hit in json.loads(result.stdout)["hits"]]

    assert ids("dense") == ["CAP-CORE-near", "CAP-CORE-close"]  # 0.3 is under the default floor
    assert ids("dense", "--min-similarity", "0.2") == ["CAP-CORE-near", "CAP-CORE-close", "CAP-CORE-far"]
    assert ids("dense", "--min-similarity", "0.6") == ["CAP-CORE-near"]
    assert set(ids("hybrid", "--min-similarity", "0.6")) == {"CAP-CORE-near"}
