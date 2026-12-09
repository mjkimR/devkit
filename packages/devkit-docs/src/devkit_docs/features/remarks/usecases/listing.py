"""``devkit docs remarks list``: the selected remarks with their signals, filtered by kind and signal
(``CAP-DOCS-volatile-remarks#list``).

An area no document carries is still listed (a remark directory may hold it); an area nothing holds lists nothing.
Nothing is written: remark files keep their bytes and modification times.
"""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.remarks.usecases.area import AreaRemarksUseCase, RemarkReport


class ListRemarksUseCase(BaseUseCase):
    """ListRemarks execution boundary: the remarks of ``area`` (``None`` every area) in the selected namespaces, kept
    when they have ``kind`` and carry ``signal`` (each ``None`` keeps all); ``notices`` holds the documents the index
    left out, then the ``REMARK_INVALID`` warnings."""

    def __init__(self, read: AreaRemarksUseCase | None = None) -> None:
        self._read = read or AreaRemarksUseCase()

    def execute(
        self,
        root: Path,
        area: str | None,
        *,
        kind: str | None = None,
        signal: str | None = None,
        namespace: str | None = None,
        all_namespaces: bool = False,
    ) -> RemarkReport:
        index = DocumentIndex.load(root)
        with index.problems_on_refusal():
            report = self._read.execute(index, area, namespace=namespace, all_namespaces=all_namespaces)
        kept = [
            view
            for view in report.remarks
            if (kind is None or view.remark.kind == kind) and (signal is None or signal in view.signal_names)
        ]
        notices: list[AdvisoryError] = [*index.problems, *report.notices]
        return RemarkReport(kept, notices)
