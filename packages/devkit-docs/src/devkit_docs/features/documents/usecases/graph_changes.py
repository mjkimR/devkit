"""Compare the citations of one captured HEAD and candidate."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from devkit.advisory import AdvisoryError, Retry
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.errors import ConfigError

from devkit_docs.features.documents.models.graph import DEFAULT_LIMIT, View
from devkit_docs.features.documents.repositories.graph_inputs import capture, load
from devkit_docs.features.documents.services.graph_changes import Change, groups, page
from devkit_docs.features.documents.usecases.graph import GraphResult, check_page, project


def compare(
    root: Path, view: View, staged: bool, report: Callable[[tuple[Change, ...], str, str], dict[str, Any]]
) -> GraphResult:
    """Capture both sides, group their changes and refuse the report when an input moved meanwhile.

    ``report`` receives the changes and the snapshot IDs of HEAD and the candidate.
    """
    inputs = capture(root, staged)
    head, candidate = inputs
    side = "staged index" if staged else "working tree"
    notices: list[AdvisoryError] = []
    graphs = []
    try:
        for snapshot, name in ((head, "HEAD"), (candidate, side)):
            try:
                index, namespaces = load(root, snapshot)
            except ConfigError as exc:
                exc.message = f"{name}: {exc.message}"
                raise
            notices.extend(index.problems)
            graphs.append(project(index, view, files=snapshot.files, namespaces=namespaces))
        unchanged = {path for path, text in head.files.items() if candidate.files.get(path) == text}
        data = report(groups(graphs[0], graphs[1], unchanged), head.identity, candidate.identity)
        latest = capture(root, staged)
        if latest != inputs:
            changed = "HEAD" if latest[0] != head else side
            raise AdvisoryError(
                f"The {changed} input changed during document comparison.",
                code="DOCS_GRAPH_CHANGED",
                retry=Retry.SAFE,
                fix=f"Wait for changes to {changed} to finish and retry the comparison.",
            )
        return data, notices
    except AdvisoryError as exc:
        vars(exc)["notices"] = tuple(notices)
        raise


class GraphChangesUseCase(BaseUseCase):
    """Compare HEAD with the working tree or commit index without writing a file."""

    def execute(
        self, root: Path, view: View, *, staged: bool = False, offset: int = 0, limit: int = DEFAULT_LIMIT
    ) -> GraphResult:
        check_page(limit, offset)
        return compare(
            root, view, staged, lambda changes, before, after: page(changes, before, after, staged, view, offset, limit)
        )
