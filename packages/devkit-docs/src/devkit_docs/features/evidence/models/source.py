"""An evidence source: a project command that writes the contract index of a suite pytest does not collect
(``CAP-DOCS-contract-evidence`` section 3.7, ``ADR-external-evidence-sources``)."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass

PYTEST = "pytest"
"""The source name of the plugin's own collection; no declared source may take it."""


@dataclass(frozen=True)
class EvidenceSource:
    """One ``[[tool.docs.evidence.sources]]`` entry: ``command`` runs without a shell from the workspace-relative
    ``cwd`` (``None`` for the workspace root); ``setup`` names how to make it runnable; ``capabilities`` are the
    canonical IDs of the capabilities whose rules its tests may name (``None``: the rules of any document, and it runs
    for every selection; ``ADR-scoped-evidence-sources``). The list holds capabilities only, so a source that has one
    never runs for, covers or leaves uncollected a rule of an invariant document."""

    name: str
    command: tuple[str, ...]
    cwd: str | None = None
    setup: str | None = None
    capabilities: tuple[str, ...] | None = None

    def runs_for(self, documents: Collection[str] | None) -> bool:
        """Whether a collection for a selection of the ``documents`` IDs runs this source (``None``: no selection,
        every source runs)."""
        return documents is None or self.capabilities is None or not set(self.capabilities).isdisjoint(documents)

    def covers(self, document_id: str) -> bool:
        """Whether a rule of ``document_id`` lies in this source's scope (every document when it declares none)."""
        return self.capabilities is None or document_id in self.capabilities
