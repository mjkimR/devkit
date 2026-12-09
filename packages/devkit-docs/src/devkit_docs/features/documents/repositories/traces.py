"""Read the outcome traces of indexed decisions from their files (``models.traces``)."""

from __future__ import annotations

from collections.abc import Iterable

from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.models.traces import OutcomeTrace, outcome_traces
from devkit_docs.features.documents.repositories.index import DocumentIndex


def decision_traces(index: DocumentIndex, decisions: Iterable[Document]) -> dict[str, tuple[OutcomeTrace, ...]]:
    """The outcome traces of each of ``decisions`` by document ID; a file that can no longer be read has none."""
    found: dict[str, tuple[OutcomeTrace, ...]] = {}
    for document in decisions:
        try:
            text = (index.root / document.path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            text = ""
        found[document.id] = tuple(outcome_traces(text))
    return found
