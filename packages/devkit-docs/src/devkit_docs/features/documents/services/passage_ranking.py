"""Scoped title, summary and heading evidence for document hybrid search."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence
from functools import cached_property

from devkit_dist.features.search import SearchDocument, SearchHit

# Bound paragraph scans independently of the requested result limit.
_PASSAGE_LIMIT = 60
_WORD = re.compile("[a-z0-9]+")
_REFERENCE = re.compile(r"\b[A-Z]{2,8}(?:-[A-Za-z0-9]+)+")
# fmt: off
_STOP = frozenset({
    "and", "or", "can", "how", "what", "for", "when", "do", "where", "why", "who", "if", "is", "with", "to",
    "a", "are", "you", "the", "after", "an", "we", "should", "does", "my", "of", "from", "out", "have", "i",
    "while", "in", "on", "that", "it", "as", "by", "per",
})
# fmt: on


def _terms(text: str) -> set[str]:
    """Light English plural folding for boosts only. BM25 retains the original multilingual tokens."""
    words = set(_WORD.findall(text.lower())) - _STOP
    return {_singular(word) for word in words}


def _singular(word: str) -> str:
    if word.endswith("ies"):
        return word[:-3] + "y"
    return word if word.endswith("ss") or len(word) == 1 else word.removesuffix("s")


class PassageRanking:
    """Prepare one set of passage features for the distinct expansions in this search."""

    def __init__(self, documents: Sequence[SearchDocument], queries: Sequence[str], *, knowledge: bool) -> None:
        self._documents = documents
        self._queries = queries
        self._knowledge = knowledge

    @cached_property
    def _features(self) -> dict[str, _Fields]:
        terms = {word for query in self._queries for word in _terms(query)}
        variants = terms | {t + "s" for t in terms} | {t[:-1] + "ies" for t in terms if t.endswith("y")}
        return {doc.id: _Fields(doc, variants, knowledge=self._knowledge) for doc in self._documents}

    @cached_property
    def _statistics(self) -> tuple[Counter[str], Counter[str]]:
        frequency: Counter[str] = Counter()
        inbound: Counter[str] = Counter()
        for fields in self._features.values():
            frequency.update(fields.title | fields.summary)
            inbound.update(fields.references)
        return frequency, inbound

    def __call__(self, query: str, hits: Sequence[SearchHit]) -> dict[str, float]:
        words = _terms(query)
        if not words or not hits:
            return {}
        frequency, inbound = self._statistics
        # Do not let smoothing swamp the signal in a small topic or namespace.
        size = len(self._features)
        prior = min(5, size)
        weights = {word: math.log((size + prior) / (frequency[word] + prior)) for word in words}
        # Hybrid contributes at most 2/61. Keep that signal when passage evidence is close.
        candidates = (self._features[hit.id] for hit in hits[:_PASSAGE_LIMIT])
        return {f.id: 0.0005 * f.score(weights, inbound[f.key]) for f in candidates}


class _Fields:
    def __init__(self, document: SearchDocument, terms: set[str], *, knowledge: bool) -> None:
        self.id = document.id
        title, _, body = document.body.partition("\n")
        if knowledge:
            self.key, summary = document.id, document.metadata
            # Glossary entry names lead metadata. Page titles lead lexical text.
            if "#" in document.id:
                title = summary.partition("\n")[0]
            body = document.body.replace("\n", "\n\n")
        else:
            self.key, _, summary = document.metadata.partition("\n")
            _, _, body = body.partition("\n")  # Area already participates in BM25.
        self.title = _terms(title)
        self.summary = _terms(summary)
        self.references = set(_REFERENCE.findall(body)) - {self.key}
        self._body = body
        self._variants = terms

    @cached_property
    def passages(self) -> list[tuple[set[str], set[str]]]:
        result: list[tuple[set[str], set[str]]] = []
        heading: set[str] = set()
        for paragraph in self._body.split("\n\n"):
            paragraph = paragraph.lstrip("\n")
            if paragraph.startswith("#"):
                heading = _terms(paragraph.partition("\n")[0])
            matched = {
                _singular(t) for t in self._variants.intersection(_WORD.findall(paragraph.lower())) if t not in _STOP
            }
            if matched:
                result.append((heading, matched))
        return result

    def score(self, weights: dict[str, float], inbound: int) -> float:
        def total(words: set[str]) -> float:
            return sum(weights[t] for t in sorted(weights.keys() & words))

        # Short titles and summaries are more specific. Count a word once per passage.
        base = 13 * total(self.title) / (2 + len(self.title)) + 105 * total(self.summary) / (15 + len(self.summary))
        counts: Counter[str] = Counter()
        best = 0.0
        for heading, matched in self.passages:
            if not matched.isdisjoint(weights):
                counts.update(matched)
                best = max(best, total(self.title | heading | matched) + 0.55 * total(matched) + 1.2 * total(heading))
        repeats = sum(weights[t] * math.log1p(min(counts[t], 12)) for t in sorted(weights.keys() & counts.keys()))
        # Cap both repeated mentions and distinct in-scope citing documents.
        return (base + best + 0.3 * repeats + total(_terms(self.key) - self.title)) * (
            1 + 0.4 * min(1, math.log1p(inbound) / 2)
        )
