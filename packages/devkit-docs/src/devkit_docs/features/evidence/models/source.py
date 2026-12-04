"""An evidence source: a project command that writes the contract index of a suite pytest does not collect
(``CAP-DOCS-contract-evidence`` section 3.7, ``ADR-external-evidence-sources``)."""

from __future__ import annotations

from dataclasses import dataclass

PYTEST = "pytest"
"""The source name of the plugin's own collection; no declared source may take it."""


@dataclass(frozen=True)
class EvidenceSource:
    """One ``[[tool.docs.evidence.sources]]`` entry: ``command`` runs without a shell from the workspace-relative
    ``cwd`` (``None`` for the workspace root); ``setup`` names how to make it runnable."""

    name: str
    command: tuple[str, ...]
    cwd: str | None = None
    setup: str | None = None
