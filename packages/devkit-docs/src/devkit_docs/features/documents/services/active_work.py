"""The active-work overlay: which proposals and specs target a document (``CAP-DOCS-document-lookup`` section 3.7).

devkit-docs knows no delivery process: every item comes from a callable registered in the entry-point group
``devkit.docs.active_work`` (devkit-development registers one). This module calls them, attaches their items to documents by
exact indexed path and reports a failing provider (``DOCS_OVERLAY_FAILED``) or skipped sources
(``DOCS_ACTIVE_WORK_PARTIAL``). It reads no work status, branch or work layout itself and writes nothing.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from importlib import metadata
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.core.extensions import ExtensionFailed, call_extensions

from devkit_docs.base.errors import ActiveWorkPartialNotice, OverlayFailedWarning
from devkit_docs.features.documents.models.active_work import ProvidedWork, WorkItem, provider_result
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.repositories.index import DocumentIndex

ACTIVE_WORK_GROUP = "devkit.docs.active_work"
"""Entry-point group of the active-work providers: each value is a callable ``provider(root, documents)`` returning
``{"items": [...], "skipped": [...]}`` (``devkit_docs.features.documents.models.active_work``)."""

Provider = Callable[[Path, Sequence[Document]], object]


@dataclass(frozen=True)
class ActiveWork:
    """The items of every provider per document ID, each list ordered by work ID then ``ref``, and the notices."""

    items: Mapping[str, tuple[WorkItem, ...]] = field(default_factory=dict)
    notices: tuple[AdvisoryError, ...] = ()

    def of(self, document_id: str) -> tuple[WorkItem, ...]:
        return self.items.get(document_id, ())


def collect_active_work(index: DocumentIndex) -> ActiveWork:
    """Call every registered provider in entry-point name order (then value) and attach its items to the indexed
    documents whose workspace-relative path one of the item's paths equals; a work ID several providers report for a
    document is kept from the first. A provider that fails is left out whole with one ``DOCS_OVERLAY_FAILED`` warning;
    one that skipped sources adds one ``DOCS_ACTIVE_WORK_PARTIAL`` notice. Without a provider the result is empty."""

    def call(entry: metadata.EntryPoint) -> ProvidedWork:
        provider: Provider = entry.load()
        return provider_result(provider(index.root, index.documents))

    by_path = {document.path: document.id for document in index.documents}
    found: dict[str, dict[str, WorkItem]] = {}
    notices: list[AdvisoryError] = []
    for outcome in call_extensions(ACTIVE_WORK_GROUP, call):
        if isinstance(outcome, ExtensionFailed):
            notices.append(
                OverlayFailedWarning(
                    f"active-work provider {outcome.name} left out: {outcome.problem}", f"extension: {outcome.name}"
                )
            )
            continue
        provided = outcome.result
        for item in provided.items:
            for path, via in item.paths:
                document_id = by_path.get(path)
                if document_id is None:
                    continue
                found.setdefault(document_id, {}).setdefault(
                    item.id, WorkItem(item.id, item.kind, item.status, item.ref, via)
                )
        if provided.skipped:
            name = outcome.name
            notices.append(
                ActiveWorkPartialNotice(
                    f"active-work provider {name} skipped {len(provided.skipped)} source(s); the active work shown "
                    "may be incomplete",
                    *(f"{source}: {reason}" for source, reason in provided.skipped),
                )
            )
    items = {
        document_id: tuple(sorted(work.values(), key=lambda item: item.order)) for document_id, work in found.items()
    }
    return ActiveWork(items, tuple(notices))
