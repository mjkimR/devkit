"""``devkit.hygiene`` extension ``docs-adr-traces``: stale planned outcome traces of accepted decisions
(``CAP-DOCS-document-model#stale-trace-notice``).

A whole-workspace ``devkit rules check -p hygiene`` calls ``stale_traces(root)``. For each Decision Outcome item of a
current ``accepted`` decision holding a ``stale`` trace (``devkit_docs.features.documents.trace_state``: marked
``(planned)`` or citing a drafted rule although what it names has landed), it returns one
``DOCS_ADR_TRACE_PLANNED_STALE`` notice whose ``[FIX]`` names the backticked trace that replaces the marker. The
existing traces are reported, never rewritten, and nothing here fails the run or changes its exit code.
"""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.base.errors import AdrTracePlannedStaleNotice
from devkit_docs.features.documents import STALE, DocumentIndex, Kind, decision_traces, replacement, trace_state

ACCEPTED = "accepted"


class StaleTraceNoticesUseCase(BaseUseCase):
    """StaleTraceNotices execution boundary: one notice per Decision Outcome item of an accepted decision that holds a
    stale trace, in path, then line order."""

    def execute(self, root: Path) -> list[AdvisoryError]:
        index = DocumentIndex.load(root)
        decisions = [
            document
            for document in index.documents
            if document.kind is Kind.DECISION
            and document.status.lower() == ACCEPTED
            and not index.is_browsing_historical(document)
        ]
        found: list[AdvisoryError] = []
        for document in decisions:
            reported: set[int] = set()
            for trace in decision_traces(index, [document])[document.id]:
                if trace.item_line in reported or trace_state(index, trace) != STALE:
                    continue
                reported.add(trace.item_line)
                found.append(
                    AdrTracePlannedStaleNotice(
                        f"{document.id}: the Decision Outcome trace '{trace.text}' is marked planned, but what it names "
                        "has landed",
                        target_files=[f"{document.path}:{trace.item_line}"],
                        fix=f"Replace the trace with: {replacement(index, trace)}",
                    )
                )
        return found


def stale_traces(root: Path) -> list[AdvisoryError] | None:
    """The ``devkit.hygiene`` entry point: the stale-trace notices of the workspace at ``root``; ``None`` without any."""
    return StaleTraceNoticesUseCase().execute(root) or None
