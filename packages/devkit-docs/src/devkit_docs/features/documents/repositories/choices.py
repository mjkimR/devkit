"""Read the same bytes for the document index, declarations, evidence and passage coordinates."""

from __future__ import annotations

from pathlib import Path

from devkit_core.core.frontmatter import parse

from devkit_docs.base.errors import DocumentInvalidWarning
from devkit_docs.base.layout import PACKAGES_DIR, anchor_of, unnamespaced
from devkit_docs.features.documents.models.choices import Declaration, Source
from devkit_docs.features.documents.models.ids import Kind, kind_of
from devkit_docs.features.documents.models.model import INVARIANTS, Document
from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.models.rules import rules_with_markers
from devkit_docs.features.documents.repositories.index import DocumentIndex, is_document_path
from devkit_docs.utils.paths import covers


def snapshot(root: Path, *, namespace_names: set[str] | None = None) -> tuple[DocumentIndex, dict[str, str]]:
    texts: dict[str, str] = {}

    def capture(path: Path) -> str:
        text = path.read_text(encoding="utf-8")
        relative = path.relative_to(root).as_posix()
        if is_document_path(relative) and relative.startswith("docs/"):
            texts[relative] = text
        return text

    return DocumentIndex.load(root, read=capture, namespace_names=namespace_names), texts


def location(path: str) -> tuple[str, list[str]]:
    mirrored = unnamespaced(path)
    namespace = path.split("/")[2] if path.startswith("docs/packages/") else GLOBAL
    return namespace, mirrored.split("/")[1:]


def visible_problems(
    problems: list[DocumentInvalidWarning], visible: set[str], paths: tuple[str, ...]
) -> dict[str, DocumentInvalidWarning]:
    """Keep problems even when a read failed before capture, including the anchors that decide membership."""
    anchors = {anchor for path in paths if (anchor := anchor_of(path))}
    return {
        path: issue
        for issue in problems
        for path in issue.target_files
        if path == "docs"
        or (path == PACKAGES_DIR and visible != {GLOBAL})
        or (path.startswith("docs/") and path != PACKAGES_DIR and location(path)[0] in visible)
        or any(covers(path, anchor) for anchor in anchors)
    }


def source(path: str, text: str, document: Document | None) -> Source | None:
    """Only feature anchors and the three precise direction homes can declare applicability.

    An invariant file is read here by its path, whether or not the index holds it as a document.
    """
    namespace, parts = location(path)
    stem = Path(path).stem
    feature = False
    rules = ()
    match parts:
        case ["behavior", "capabilities" | "usecases", area, _] if document and document.id == stem:
            name, feature, rules = document.id, True, document.rules
        case ["direction", "steering", _] | ["direction", "steering", _, _]:
            name, area = f"{namespace}/steering/{stem}", ""
        case ["direction", "intents", _, _]:
            name, area = f"{namespace}/intent/{stem}", ""
        case ["direction", "invariants", area, _] if stem.startswith("INV-"):
            name = stem
            rules, _ = rules_with_markers(text)
        case _:
            return None
    header = document.frontmatter if document else parse(text).data or {}
    status = str(header.get("status", "active")).strip().lower()
    if status in {"retired", "superseded", "rejected"}:
        return None
    item = Source(name, namespace, path, area, feature, status, text.split("\n"), rules)
    item.scan(text)
    if feature and document and INVARIANTS in header:
        item.invariant_targets = _invariant_targets(item, document)
        if not item.declarations:
            item.declarations.append(Declaration(1, "all"))
        for block in item.declarations:
            block.fields.setdefault("Applies", [])
    return item


def _invariant_targets(item: Source, document: Document) -> list[str]:
    """Validate typed links before they can take the more permissive Applies routes."""
    links = document.frontmatter[INVARIANTS]
    if not isinstance(links, list):
        item.invariant_problems.append(("", "invariants must be a list of invariant document IDs"))
        return []
    if document.kind is not Kind.CAPABILITY:
        reason = "invariants is valid only on capabilities"
        item.invariant_problems.extend((link if isinstance(link, str) else "", reason) for link in links or [""])
        return []
    targets = []
    for index, link in enumerate(links):
        if isinstance(link, str) and kind_of(link) is Kind.INVARIANT:
            targets.append(link)
        else:
            target = link if isinstance(link, str) else ""
            reason = f"invariants[{index}] must name an invariant document, got {link!r}"
            item.invariant_problems.append((target, reason))
    return targets
