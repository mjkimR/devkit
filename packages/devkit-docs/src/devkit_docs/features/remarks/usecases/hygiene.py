"""``devkit.hygiene`` extension ``docs-remarks``: the signals of every remark (``CAP-DOCS-volatile-remarks#remark-hygiene``).

A whole-workspace ``devkit rules check -p hygiene`` calls ``remark_signals(root)``. It reads the remarks of every docs
root through ``AreaRemarksUseCase`` and returns, in remark order (area, then ID), one ``REMARK_SIGNAL`` notice per
signal of each remark, its ``[FIX]`` the signal's own fix, followed by one ``REMARK_INVALID`` warning per invalid
remark file. Nothing is written and no Git is read; a signal never changes the exit code
(``CAP-DOCS-volatile-remarks#signals-never-block``).
"""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.remarks.models.errors import RemarkSignalNotice
from devkit_docs.features.remarks.usecases.area import AreaRemarksUseCase


class RemarkSignalsUseCase(BaseUseCase):
    """RemarkSignals execution boundary: one notice per signal of every remark of every docs root, in remark order,
    then the ``REMARK_INVALID`` warnings."""

    def execute(self, root: Path) -> list[AdvisoryError]:
        report = AreaRemarksUseCase().execute(DocumentIndex.load(root), None, every_root=True)
        found: list[AdvisoryError] = [
            RemarkSignalNotice(
                f"{view.remark.id}: {signal.name} ({signal.detail})",
                target_files=[view.remark.path],
                fix=signal.fix,
            )
            for view in report.remarks
            for signal in view.signals
        ]
        return [*found, *report.notices]


def remark_signals(root: Path) -> list[AdvisoryError] | None:
    """The ``devkit.hygiene`` entry point: the remark notices of the workspace at ``root``; ``None`` without any."""
    return RemarkSignalsUseCase().execute(root) or None
