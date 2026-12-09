"""Remark signals (``CAP-DOCS-volatile-remarks#remark-signals``): computed from the index and the anchor files.

In ``SIGNALS`` order: ``drifted`` (an anchor's current digest differs, or its file is missing or unreadable),
``target-settled`` (a target's document is browsing-historical), ``issue-closed`` (the ``tracked_by`` document is),
``unresolved`` (a target, ``tracked_by`` or backticked body ID resolves to no document or rule), ``area-unknown`` (no
indexed document, historical included, carries the remark's area) and ``promotion-candidate`` (renewed
``PROMOTION_THRESHOLD`` times or more). A signal never blocks and never changes a remark; each carries the authored
change that settles it.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable

from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_docs.features.documents import Document, DocumentIndex
from devkit_docs.features.remarks.models.remark import (
    AREA_UNKNOWN,
    DRIFTED,
    ISSUE_CLOSED,
    PROMOTION_CANDIDATE,
    PROMOTION_THRESHOLD,
    REMARKS_DIR,
    TARGET_SETTLED,
    UNRESOLVED,
    Remark,
    Signal,
)
from devkit_docs.features.remarks.services.references import body_ids, target_document, tracked_document

type CurrentDigest = Callable[[str], str | None]
"""The current digest of an anchor path, ``None`` when its file is missing, invalid or unreadable."""


def known_areas(documents: Iterable[Document]) -> set[str]:
    """The lower-cased non-empty ``area`` values of ``documents``."""
    return {document.area.strip().lower() for document in documents if document.area.strip()}


def _drifted(remark: Remark, current: CurrentDigest) -> Signal | None:
    details = []
    for anchor in remark.anchors:
        digest = current(anchor.path)
        if digest is None:
            details.append(f"anchor {anchor.path} is missing")
        elif digest != anchor.digest:
            details.append(f"anchor {anchor.path} changed")
    if not details:
        return None
    return Signal(
        DRIFTED,
        "; ".join(details),
        f"Re-verify the remark, then run `{DEVKIT} docs remarks renew {remark.id}`; edit or delete {remark.path} if "
        "it no longer holds",
    )


def _settled(index: DocumentIndex, remark: Remark) -> Signal | None:
    settled = [
        target
        for target in remark.targets
        if (document := target_document(index, target)) is not None and index.is_browsing_historical(document)
    ]
    if not settled:
        return None
    return Signal(
        TARGET_SETTLED,
        "; ".join(f"target {target} is historical" for target in settled),
        f"Delete {remark.path} if the fact no longer applies, or edit its targets",
    )


def _closed(index: DocumentIndex, remark: Remark) -> Signal | None:
    if remark.tracked_by is None:
        return None
    document = tracked_document(index, remark.tracked_by)
    if document is None or not index.is_browsing_historical(document):
        return None
    return Signal(
        ISSUE_CLOSED,
        f"tracked_by {remark.tracked_by} is historical",
        f"Delete {remark.path} if the tracked issue settled the fact, or edit its tracked_by",
    )


def _unresolved(index: DocumentIndex, remark: Remark) -> Signal | None:
    missing: list[str] = []
    for target in remark.targets:
        if target_document(index, target) is None and target not in missing:
            missing.append(target)
    if (
        remark.tracked_by is not None
        and tracked_document(index, remark.tracked_by) is None
        and remark.tracked_by not in missing
    ):
        missing.append(remark.tracked_by)
    for written in body_ids(remark.body):
        if target_document(index, written) is None and written not in missing:
            missing.append(written)
    if not missing:
        return None
    return Signal(
        UNRESOLVED,
        "; ".join(f"{written} resolves to no document or rule" for written in missing),
        f"Correct the ID in {remark.path}",
    )


def _area_unknown(index: DocumentIndex, remark: Remark, areas: set[str]) -> Signal | None:
    if remark.area.lower() in areas:
        return None
    carried = sorted(
        {
            document.area.strip().lower()
            for target in remark.targets
            if (document := target_document(index, target)) is not None and document.area.strip()
        }
    )
    directory = carried[0] if len(carried) == 1 else "<area>"
    return Signal(
        AREA_UNKNOWN,
        f"no indexed document carries the area {remark.area}",
        f"Move {remark.path} into `{remark.docs_root}/{REMARKS_DIR}/{directory}/` of the area its targets now carry",
    )


def _promotion(remark: Remark) -> Signal | None:
    if remark.renewals < PROMOTION_THRESHOLD:
        return None
    return Signal(
        PROMOTION_CANDIDATE,
        f"renewed {remark.renewals} times",
        "Write the lasting fact into its durable home, then delete the remark and cite that ID in the commit message",
    )


def remark_signals(index: DocumentIndex, remark: Remark, areas: set[str], current: CurrentDigest) -> tuple[Signal, ...]:
    """The signals of ``remark`` in ``SIGNALS`` order; ``areas`` is ``known_areas`` of every indexed document."""
    found = (
        _drifted(remark, current),
        _settled(index, remark),
        _closed(index, remark),
        _unresolved(index, remark),
        _area_unknown(index, remark, areas),
        _promotion(remark),
    )
    return tuple(signal for signal in found if signal is not None)
