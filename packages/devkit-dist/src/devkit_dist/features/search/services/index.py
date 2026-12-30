"""``SearchIndex``: lexical, dense or hybrid ranking over a fixed set of documents.

A document has ``metadata`` (a title and description: the text written for
finding it, in English) and an optional ``body``. Lexical ranking (BM25) reads
both; dense ranking embeds only the metadata, because the embedding model is
English-only and a body may be in any language. Hybrid ranking fuses the two
rankings with Reciprocal Rank Fusion. ``auto`` (the default) is hybrid when the
dense dependencies are installed and lexical otherwise. Filtering (scopes,
namespaces, exact id matches) is the caller's: it indexes the documents it wants
ranked.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import TYPE_CHECKING

from devkit_dist.features.search.models.contracts import (
    BatchSearchHit,
    BatchSearchResult,
    SearchContribution,
    SearchDocument,
    SearchHit,
    SearchMode,
)
from devkit_dist.features.search.models.errors import ModelNotFoundError, SearchExtraMissingError
from devkit_dist.features.search.services.dense import DEFAULT_MODEL, Embedder, load_embedder
from devkit_dist.features.search.services.fusion import reciprocal_rank_fusion
from devkit_dist.features.search.services.lexical import Bm25

if TYPE_CHECKING:
    import numpy as np


class SearchIndex:
    """Ranks ``documents`` against queries; ids must be unique.

    The embedding model is loaded, and the documents embedded, on the first dense,
    hybrid or ``auto`` search, so a lexical search never imports numpy. Pass
    ``embedder`` to share one loaded model between indexes.
    An optional hybrid_boost receives each query and its ordered hybrid hits.
    It supplies nonnegative additions by id before cross-query voting.
    Only hits already in the hybrid ranking can receive a boost.
    """

    def __init__(
        self,
        documents: Iterable[SearchDocument],
        *,
        embedder: Embedder | None = None,
        model: str = DEFAULT_MODEL,
        hybrid_boost: Callable[[str, Sequence[SearchHit]], Mapping[str, float]] | None = None,
    ) -> None:
        self.documents = tuple(documents)
        ids = [document.id for document in self.documents]
        if len(set(ids)) != len(ids):
            raise ValueError("SearchIndex: document ids must be unique")
        self._bm25 = Bm25([f"{document.metadata}\n{document.body}" for document in self.documents])
        self._embedder = embedder
        self._model = model
        self._hybrid_boost = hybrid_boost
        self._vectors: np.ndarray | None = None
        self._dense_available: bool | None = None

    @property
    def embedder(self) -> Embedder:
        """The embedding model, loaded from its package on first use."""
        if self._embedder is None:
            self._embedder = load_embedder(self._model)
        return self._embedder

    def resolve_mode(self, mode: SearchMode) -> SearchMode:
        """The mode a search runs in: ``mode`` itself, or for ``AUTO`` hybrid when the model loads, else lexical.

        ``AUTO`` falls back to lexical only when the dense dependencies are not
        installed (``SEARCH_EXTRA_MISSING``, ``SEARCH_MODEL_NOT_FOUND``); a
        broken model package still raises ``SEARCH_MODEL_INVALID``.
        """
        if mode is not SearchMode.AUTO:
            return mode
        if self._dense_available is None:
            try:
                self.embedder  # noqa: B018 - loads the model
                self._dense_available = True
            except (SearchExtraMissingError, ModelNotFoundError):
                self._dense_available = False
        return SearchMode.HYBRID if self._dense_available else SearchMode.LEXICAL

    def search(
        self,
        query: str,
        *,
        mode: SearchMode = SearchMode.AUTO,
        min_score: float = 0.0,
        min_similarity: float = 0.0,
    ) -> list[SearchHit]:
        """Matching documents, best first (ties by id).

        The lexical ranking keeps documents whose BM25 score is positive and at
        least ``min_score``; the dense ranking those whose cosine similarity is
        positive and at least ``min_similarity``. A hybrid hit is in at least one
        of the two and scores its fused value plus any caller boost.
        """
        return self._search(query, self.resolve_mode(mode), min_score, min_similarity)

    def search_many(
        self,
        queries: Sequence[str],
        *,
        mode: SearchMode = SearchMode.AUTO,
        min_score: float = 0.0,
        min_similarity: float = 0.0,
    ) -> BatchSearchResult:
        """Rank each distinct prepared string once and retain every contributing rank.

        One distinct query keeps its original scores. Multiple queries vote by
        reciprocal rank with k=1, after any within-query hybrid fusion.
        """
        if isinstance(queries, str) or not queries:
            raise ValueError("search_many requires a nonempty sequence of queries")
        ordinals: dict[str, int] = {}
        for ordinal, query in enumerate(queries, start=1):
            if not isinstance(query, str) or not query.strip():
                raise ValueError(f"query {ordinal} must be a nonblank string")
            ordinals.setdefault(query, ordinal)

        mode = self.resolve_mode(mode)
        if len(ordinals) == 1:
            ranking = self._search(queries[0], mode, min_score, min_similarity)
            return BatchSearchResult(
                mode,
                tuple(
                    BatchSearchHit(hit.id, hit.score, (SearchContribution(1, rank),))
                    for rank, hit in enumerate(ranking, start=1)
                ),
            )

        rankings: list[list[str]] = []
        contributions: dict[str, list[SearchContribution]] = {}
        for query, ordinal in ordinals.items():
            ranking = self._search(query, mode, min_score, min_similarity)
            rankings.append([hit.id for hit in ranking])
            for rank, hit in enumerate(ranking, start=1):
                contributions.setdefault(hit.id, []).append(SearchContribution(ordinal, rank))
        scores = reciprocal_rank_fusion(rankings, k=1)
        return BatchSearchResult(
            mode,
            tuple(
                BatchSearchHit(hit.id, hit.score, tuple(contributions[hit.id])) for hit in _ranked(scores.items(), 0.0)
            ),
        )

    def _search(self, query: str, mode: SearchMode, min_score: float, min_similarity: float) -> list[SearchHit]:
        if mode is SearchMode.LEXICAL:
            hits = self._lexical(query, min_score)
        elif mode is SearchMode.DENSE:
            hits = self._dense(query, min_similarity)
        else:
            fused = reciprocal_rank_fusion(
                [
                    [hit.id for hit in self._lexical(query, min_score)],
                    [hit.id for hit in self._dense(query, min_similarity)],
                ]
            )
            if fused and self._hybrid_boost is not None:
                boosts = self._hybrid_boost(query, _ranked(fused.items(), 0.0))
                for key in fused:
                    fused[key] += max(0.0, boosts.get(key, 0.0))
            hits = _ranked(fused.items(), 0.0)
        return hits

    def _lexical(self, query: str, floor: float) -> list[SearchHit]:
        scores = self._bm25.scores(query)
        return _ranked(((document.id, score) for document, score in zip(self.documents, scores, strict=True)), floor)

    def _dense(self, query: str, floor: float) -> list[SearchHit]:
        if self._vectors is None:
            self._vectors = self.embedder.encode([document.metadata for document in self.documents])
        similarities = self._vectors @ self.embedder.encode([query])[0]
        return _ranked(
            (
                (document.id, float(similarity))
                for document, similarity in zip(self.documents, similarities.tolist(), strict=True)
            ),
            floor,
        )


def _ranked(scores: Iterable[tuple[str, float]], floor: float) -> list[SearchHit]:
    hits = [SearchHit(id, score) for id, score in scores if score > 0 and score >= floor]
    hits.sort(key=lambda hit: (-hit.score, hit.id))
    return hits
