"""Governance decisions and reachability over the shared UX and use case readers.

The flow graph is computed per use case: its entries are the elements cited by the first main step, by a main step
whose preceding step cites none and by an extension; its edges are the interactions of the elements the use case's
steps cite and of the panels those elements' Content names. A step is terminal (the element it cites needs no exit)
when it is the last main step, an extension that ends the use case, or a step whose next step (an extension's being
the step it resumes at) cites no element.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from devkit_docs.features.documents import (
    RETIRED,
    Document,
    DocumentIndex,
    Kind,
    Step,
    UseCase,
    UxDocument,
    living_status,
    use_case,
    ux_document,
)
from devkit_docs.features.governance.services.documents import is_material

__all__ = [
    "ELEMENTS",
    "Model",
    "Step",
    "UseCase",
    "UxDocument",
    "agrees",
    "current",
    "model",
    "use_case",
    "ux_document",
]

ELEMENTS = ("screen", "modal", "panel")


@dataclass(frozen=True, slots=True)
class Model:
    """Every current UX document and use case of the index, by canonical ID."""

    screens: dict[str, UxDocument]
    usecases: dict[str, UseCase]

    def reachable(self, usecase: UseCase) -> set[str]:
        """The elements reachable from ``usecase``'s entries over its edges."""
        cited = usecase.cited()
        seen: set[str] = set()
        expand: set[str] = set()
        queue = sorted(usecase.entries())
        while queue:
            current = queue.pop()
            if current in seen:
                continue
            seen.add(current)
            screen = self.screens.get(current)
            if screen is None or (current not in cited and current not in expand):
                continue
            panels = {name for name in screen.content if self.element(name) == "panel"}
            expand.update(panels)
            queue.extend(sorted((screen.targets() | panels) - seen))
        return seen

    def element(self, screen_id: str) -> object:
        screen = self.screens.get(screen_id)
        return screen.element if screen is not None else None


def agrees(screen: Document, usecase: Document) -> bool:
    """Whether a UX document and a use case it lists are held to their cross-document agreement: both have the same
    Living Spec status and neither is retired (``CAP-GOV-spec-rules`` 3.15 and 3.16 rule 1)."""
    status = living_status(screen.frontmatter.get("status"))
    return status != RETIRED and status == living_status(usecase.frontmatter.get("status"))


def current(index: DocumentIndex, kind: Kind) -> list[Document]:
    """The current documents of ``kind`` outside materials, each canonical ID once, in path order."""
    found: dict[str, Document] = {}
    for document in sorted(index.documents, key=lambda d: d.path):
        if document.kind is kind and not is_material(document) and not index.is_historical(document):
            canonical = index.canonical(document.id)
            if canonical is not None and canonical[0] is document:
                found.setdefault(document.id, document)
    return list(found.values())


def model(index: DocumentIndex, read: Callable[[str], str | None]) -> Model:
    """Every current UX document and use case; ``read(path)`` returns a file's text or ``None``."""
    screens: dict[str, UxDocument] = {}
    for document in current(index, Kind.UX):
        text = read(document.path)
        if text is not None:
            screens[document.id] = ux_document(index, document, text)
    usecases: dict[str, UseCase] = {}
    for document in current(index, Kind.USECASE):
        text = read(document.path)
        if text is not None:
            usecases[document.id] = use_case(index, document, text)
    return Model(screens, usecases)
