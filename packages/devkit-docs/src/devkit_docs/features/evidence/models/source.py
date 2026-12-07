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
    canonical IDs of the capabilities its tests may name (``None``: any, and it runs for every selection;
    ``ADR-scoped-evidence-sources``)."""

    name: str
    command: tuple[str, ...]
    cwd: str | None = None
    setup: str | None = None
    capabilities: tuple[str, ...] | None = None

    def runs_for(self, capabilities: Collection[str] | None) -> bool:
        """Whether a collection for a selection of ``capabilities`` runs this source (``None``: no selection, every
        source runs)."""
        return capabilities is None or self.capabilities is None or not set(self.capabilities).isdisjoint(capabilities)

    def covers(self, capability: str) -> bool:
        """Whether a rule of ``capability`` lies in this source's scope (every capability when it declares none)."""
        return self.capabilities is None or capability in self.capabilities
