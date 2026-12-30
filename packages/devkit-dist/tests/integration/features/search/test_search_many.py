"""Independent query rankings over one index, with evidence for every returned key."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

import pytest
from devkit_dist.features.search import (
    BatchSearchHit,
    Embedder,
    ModelInvalidError,
    ModelNotFoundError,
    SearchContribution,
    SearchDocument,
    SearchExtraMissingError,
    SearchHit,
    SearchIndex,
    SearchMode,
)
from distsupport.search import write_model

DOCUMENTS = [
    SearchDocument("C", "trim"),
    SearchDocument("B", "sprite trim"),
    SearchDocument("A", "sprite"),
]


@pytest.fixture
def embedder(tmp_path: Path) -> Embedder:
    vectors = {"sprite": [1.0, 0.0], "trim": [0.0, 1.0]}
    return Embedder.from_directory(write_model(tmp_path / "model", vectors))


@pytest.mark.parametrize("queries", ["sprite", [], [""], ["sprite", " \t"]])
def test_invalid_batch_fails_before_mode_resolution(queries: Sequence[str], monkeypatch: pytest.MonkeyPatch) -> None:
    index = SearchIndex(DOCUMENTS)
    monkeypatch.setattr(index, "resolve_mode", lambda mode: pytest.fail("resolved mode before validation"))
    with pytest.raises(ValueError):
        index.search_many(queries)


@pytest.mark.parametrize("mode", list(SearchMode))
def test_one_distinct_query_preserves_scores_and_order(mode: SearchMode, embedder: Embedder) -> None:
    index = SearchIndex(DOCUMENTS, embedder=embedder)
    single = index.search("sprite", mode=mode)
    result = index.search_many(["sprite"], mode=mode)
    assert result == index.search_many(["sprite", "sprite"], mode=mode)
    assert result.mode is (SearchMode.HYBRID if mode is SearchMode.AUTO else mode)
    assert [(hit.id, hit.score) for hit in result.hits] == [(hit.id, hit.score) for hit in single]
    assert [hit.contributions for hit in result.hits] == [(SearchContribution(1, 1),), (SearchContribution(1, 2),)]
    if result.mode is SearchMode.HYBRID:
        assert result.hits[0].score == 2 / 61


@pytest.mark.parametrize("mode", list(SearchMode))
def test_two_second_places_beat_either_first_place(mode: SearchMode, embedder: Embedder) -> None:
    index = SearchIndex(DOCUMENTS, embedder=embedder)
    result = index.search_many(["trim", "trim", "sprite"], mode=mode)
    assert result.hits == (
        BatchSearchHit("B", 2 / 3, (SearchContribution(1, 2), SearchContribution(3, 2))),
        BatchSearchHit("A", 1 / 2, (SearchContribution(3, 1),)),
        BatchSearchHit("C", 1 / 2, (SearchContribution(1, 1),)),
    )


def test_first_beats_two_eighth_places() -> None:
    documents = [SearchDocument(f"{term}-{i}", term) for term in ("sprite", "trim") for i in range(7)]
    documents.append(SearchDocument("both", "sprite trim"))
    hits = SearchIndex(documents).search_many(["trim", "sprite"], mode=SearchMode.LEXICAL).hits
    assert len(hits) == 15
    assert hits[0].id == "sprite-0"
    assert hits[1].id == "trim-0"
    assert hits[6] == BatchSearchHit("both", 2 / 9, (SearchContribution(1, 8), SearchContribution(2, 8)))


def test_keys_are_opaque_and_prepared_strings_use_exact_equality() -> None:
    index = SearchIndex([SearchDocument(f"guide.md#{key}", "sprite") for key in ("b", "a")])
    result = index.search_many(["sprite", "Sprite", " sprite "], mode=SearchMode.LEXICAL)
    assert [hit.id for hit in result.hits] == ["guide.md#a", "guide.md#b"]
    for rank, hit in enumerate(result.hits, start=1):
        assert hit.contributions == tuple(SearchContribution(i, rank) for i in (1, 2, 3))


def test_empty_rankings_and_floors_apply_before_fusion(embedder: Embedder) -> None:
    index = SearchIndex(DOCUMENTS, embedder=embedder)
    queries = ["unknown", "sprite"]
    result = index.search_many(queries, min_score=10, min_similarity=0.9)
    assert result.hits == (BatchSearchHit("A", 0.5, (SearchContribution(2, 1),)),)
    empty = index.search_many(queries, min_score=10, min_similarity=1.1)
    assert empty.mode is SearchMode.HYBRID
    assert empty.hits == ()


@pytest.mark.parametrize("mode", list(SearchMode))
def test_encode_corpus_once_and_only_distinct_queries(
    mode: SearchMode, embedder: Embedder, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[Sequence[str]] = []
    encode = embedder.encode
    monkeypatch.setattr(embedder, "encode", lambda texts: calls.append(texts) or encode(texts))
    index = SearchIndex(DOCUMENTS, embedder=embedder)
    index.search_many(["sprite", "sprite", "trim"], mode=mode)
    if mode is SearchMode.LEXICAL:
        assert calls == []
    else:
        assert calls == [["trim", "sprite trim", "sprite"], ["sprite"], ["trim"]]


@pytest.mark.parametrize("missing", [SearchExtraMissingError, ModelNotFoundError])
def test_only_auto_falls_back_for_missing_dependencies(
    missing: type[SearchExtraMissingError | ModelNotFoundError], monkeypatch: pytest.MonkeyPatch
) -> None:
    def unavailable(name: str) -> Embedder:
        raise missing(name)

    monkeypatch.setattr("devkit_dist.features.search.services.index.load_embedder", unavailable)
    index = SearchIndex(DOCUMENTS)
    queries = ["sprite", "trim"]
    result = index.search_many(queries)
    assert result.mode is SearchMode.LEXICAL
    assert result == index.search_many(queries, mode=SearchMode.LEXICAL)
    for mode in (SearchMode.DENSE, SearchMode.HYBRID):
        with pytest.raises(missing):
            index.search_many(queries, mode=mode)


def test_invalid_model_fails_every_loading_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    def broken(name: str) -> Embedder:
        raise ModelInvalidError(f"{name} has invalid weights")

    monkeypatch.setattr("devkit_dist.features.search.services.index.load_embedder", broken)
    index = SearchIndex(DOCUMENTS)
    queries = ["sprite", "trim"]
    for mode in (SearchMode.AUTO, SearchMode.DENSE, SearchMode.HYBRID):
        with pytest.raises(ModelInvalidError):
            index.search_many(queries, mode=mode)
    assert index.search_many(queries, mode=SearchMode.LEXICAL).hits


def test_lexical_batch_never_imports_dense_dependencies() -> None:
    probe = (
        "import sys\n"
        "from devkit_dist.features.search import SearchDocument, SearchIndex, SearchMode\n"
        "index = SearchIndex([SearchDocument('a', 'sprite')])\n"
        "assert index.search_many(['sprite', 'trim'], mode=SearchMode.LEXICAL).hits\n"
        "assert not {'numpy', 'tokenizers'} & set(sys.modules)\n"
    )
    subprocess.run([sys.executable, "-c", probe], check=True)


def test_hybrid_boost_precedes_each_vote_and_cannot_admit_filtered_hits(embedder: Embedder) -> None:
    calls: list[str] = []

    def boost(query: str, hits: Sequence[SearchHit]) -> dict[str, float]:
        assert list(hits) == sorted(hits, key=lambda hit: (-hit.score, hit.id))
        calls.append(query)
        return {"B": 1.0, "absent": 2.0}

    index = SearchIndex(DOCUMENTS, embedder=embedder, hybrid_boost=boost)
    for mode in (SearchMode.DENSE, SearchMode.LEXICAL):
        assert index.search("trim", mode=mode) == SearchIndex(DOCUMENTS, embedder=embedder).search("trim", mode=mode)
    assert calls == []
    result = index.search_many(["trim", "sprite", "trim"], mode=SearchMode.HYBRID)
    assert calls == ["trim", "sprite"]
    assert result.hits[0] == BatchSearchHit("B", 1.0, (SearchContribution(1, 1), SearchContribution(2, 1)))
    assert {hit.id for hit in result.hits} == {"A", "B", "C"}
