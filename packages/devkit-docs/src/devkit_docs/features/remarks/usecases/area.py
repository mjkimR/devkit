"""The public remark read: the remarks of an area, or of every area, with their signals (``CAP-DOCS-volatile-remarks``).

``AreaRemarksUseCase`` is what ``devkit docs remarks list``, ``AreaRollupUseCase`` given ``with_remarks`` and the
hygiene extension read. Remarks are selected as ``AreaRollupUseCase`` selects documents (``namespace``,
``all_namespaces``, else the current directory's namespace; a remark under ``docs/remarks/`` is ``global``);
``every_root`` reads every docs root regardless of the selection. Signals are computed on the call; nothing is
written and no Git is read.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.services.namespaces import select
from devkit_docs.features.remarks.models.errors import RemarkInvalidWarning
from devkit_docs.features.remarks.models.remark import Remark, RemarkView
from devkit_docs.features.remarks.repositories.store import InvalidFile, anchor_bytes, docs_roots, scan
from devkit_docs.features.remarks.services.digest import content_digest
from devkit_docs.features.remarks.services.signals import known_areas, remark_signals


@dataclass(frozen=True)
class RemarkReport:
    """The selected remarks with their signals, by area, then ID, and ``notices``: one ``REMARK_INVALID`` warning per
    selected invalid remark file, in path order."""

    remarks: list[RemarkView] = field(default_factory=list)
    notices: list[AdvisoryError] = field(default_factory=list)


def current_digest(root: Path) -> Callable[[str], str | None]:
    """The current digest of an anchor path of the workspace ``root`` (``None`` when missing, invalid or
    unreadable)."""

    def current(path: str) -> str | None:
        data = anchor_bytes(root, path)
        return content_digest(data) if data is not None else None

    return current


def views(index: DocumentIndex, remarks: Sequence[Remark]) -> list[RemarkView]:
    """``remarks`` with their signals, by area, then ID."""
    areas = known_areas(index.documents)
    current = current_digest(index.root)
    ordered = sorted(remarks, key=lambda remark: (remark.area.lower(), remark.id, remark.path))
    return [RemarkView(remark, remark_signals(index, remark, areas, current)) for remark in ordered]


def invalid_warning(invalid: InvalidFile) -> RemarkInvalidWarning:
    return RemarkInvalidWarning(f"{invalid.path}: {invalid.reason}", target_files=[invalid.path])


class AreaRemarksUseCase(BaseUseCase):
    """AreaRemarks execution boundary: the remarks of ``area`` (matched case-insensitively to the remark directory;
    ``None`` every area) in the selected namespaces, or in every docs root when ``every_root``."""

    def execute(
        self,
        index: DocumentIndex,
        area: str | None,
        *,
        namespace: str | None = None,
        all_namespaces: bool = False,
        every_root: bool = False,
    ) -> RemarkReport:
        root = index.root
        selection = None
        if not every_root:
            namespaces = read_docs_config(root).namespaces
            cwd = root if all_namespaces else Path.cwd()
            selection = select(namespaces, root, cwd, namespace, all_namespaces)

        def selected(name: str) -> bool:
            return selection is None or selection.matches(name)

        wanted = area.strip().lower() if area is not None else None
        found = scan(root, docs_roots(root))
        remarks = [
            remark
            for remark in found.remarks
            if selected(remark.namespace) and (wanted is None or remark.area.lower() == wanted)
        ]
        invalid = [
            item
            for item in found.invalid
            if selected(item.namespace) and (wanted is None or (item.area is not None and item.area.lower() == wanted))
        ]
        return RemarkReport(views(index, remarks), [invalid_warning(item) for item in invalid])
