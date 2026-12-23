"""The blockers overlay: what holds indexed documents up (``CAP-DOCS-document-lookup`` section 3.9).

devkit-docs knows no delivery process: every blocker comes from a callable registered in the entry-point group
``devkit.docs.blockers`` (devkit-development registers one), and only ``AreaRollupUseCase`` given ``blockers`` calls them
(``devkit_docs.features.evidence.usecases.area``). This module
calls them, attaches their blockers to documents by exact indexed path and reports a failing provider
(``DOCS_OVERLAY_FAILED``) or skipped sources (``DOCS_BLOCKERS_PARTIAL``). It reads no work status, envelope, feedback
severity or branch itself and writes nothing.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.core.extensions import ExtensionFailed, call_extensions

from devkit_docs.base.errors import BlockersPartialNotice, OverlayFailedWarning
from devkit_docs.features.documents.models.blockers import Blocker, ProvidedBlockers, provider_result
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.repositories.index import DocumentIndex

BLOCKERS_GROUP = "devkit.docs.blockers"
"""Entry-point group of the blocker providers: each value is a callable ``provider(root, documents)`` returning
``{"items": [...], "skipped": [...]}`` (``devkit_docs.features.documents.models.blockers``)."""

Provider = Callable[[Path, Sequence[Document]], object]


@dataclass(frozen=True)
class Blockers:
    """The blockers of every provider attached to at least one indexed document, ordered by ID, and the notices."""

    items: tuple[Blocker, ...] = ()
    notices: tuple[AdvisoryError, ...] = ()


def collect_blockers(index: DocumentIndex) -> Blockers:
    """Call every registered provider in entry-point name order (then value) and attach each blocker to the indexed
    documents whose workspace-relative path one of its paths equals; a blocker ID reported more than once is kept
    from its first report (the provider loaded first), and a blocker attached to no indexed document is dropped. A
    provider that fails is left out whole with one ``DOCS_OVERLAY_FAILED`` warning; one that skipped sources adds one
    ``DOCS_BLOCKERS_PARTIAL`` notice. Without a provider the result is empty."""

    def call(entry: metadata.EntryPoint) -> ProvidedBlockers:
        provider: Provider = entry.load()
        return provider_result(provider(index.root, index.documents))

    by_path = {document.path: document.id for document in index.documents}
    seen: set[str] = set()
    found: list[Blocker] = []
    notices: list[AdvisoryError] = []
    for outcome in call_extensions(BLOCKERS_GROUP, call):
        if isinstance(outcome, ExtensionFailed):
            notices.append(
                OverlayFailedWarning(
                    f"blocker provider {outcome.name} left out: {outcome.problem}", f"extension: {outcome.name}"
                )
            )
            continue
        provided = outcome.result
        for item in provided.items:
            if item.id in seen:
                continue
            seen.add(item.id)
            documents = sorted({by_path[path] for path in item.paths if path in by_path})
            if documents:
                found.append(Blocker(item.id, item.kind, item.summary, item.source, tuple(documents)))
        if provided.skipped:
            notices.append(
                BlockersPartialNotice(
                    f"blocker provider {outcome.name} skipped {len(provided.skipped)} source(s); the blockers shown "
                    "may be incomplete",
                    *(f"{source}: {reason}" for source, reason in provided.skipped),
                )
            )
    return Blockers(tuple(sorted(found, key=lambda blocker: blocker.id)), tuple(notices))
