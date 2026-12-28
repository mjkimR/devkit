"""Search query mode, indexed documents and ranked results."""

import dataclasses
from enum import StrEnum


class SearchMode(StrEnum):
    AUTO = "auto"  # hybrid when the search extra is installed, else lexical
    LEXICAL = "lexical"  # BM25 over metadata and body; standard library only
    DENSE = "dense"  # cosine similarity of metadata embeddings; needs the search extra
    HYBRID = "hybrid"  # Reciprocal Rank Fusion of the lexical and dense rankings; needs the search extra


@dataclasses.dataclass(frozen=True)
class SearchDocument:
    id: str
    metadata: str
    body: str = ""


@dataclasses.dataclass(frozen=True)
class SearchHit:
    id: str
    score: float


@dataclasses.dataclass(frozen=True, slots=True)
class SearchContribution:
    """First input position and position in its ranking, both one-based."""

    ordinal: int
    rank: int


@dataclasses.dataclass(frozen=True)
class BatchSearchHit(SearchHit):
    contributions: tuple[SearchContribution, ...]


@dataclasses.dataclass(frozen=True)
class BatchSearchResult:
    mode: SearchMode
    hits: tuple[BatchSearchHit, ...]
