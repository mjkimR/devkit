"""Open the citations or interaction rows behind any graph handle."""

from __future__ import annotations

from pathlib import Path

from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.invocation import devkit_command

from devkit_docs.features.documents.models.graph import View
from devkit_docs.features.documents.repositories.graph import read_index
from devkit_docs.features.documents.usecases.graph import GraphResult, capture_index, check_page, project

# A handle opens in every view that lists it, so rebuild its evidence from all documents.
_ALL = View(history=True)


class GraphDetailUseCase(BaseUseCase):
    """Choose the evidence by the handle's prefix, check the handle against it and page the occurrences."""

    def execute(self, root: Path, handle: str, offset: int, limit: int) -> GraphResult:
        check_page(limit, offset)
        kind = handle.partition("-")[0]
        if kind == "h":
            from devkit_docs.features.documents.services.graph import detail as hop_detail

            index = read_index(root)
            with index.problems_on_refusal():
                return hop_detail(project(index, _ALL), handle, offset, limit), index.problems
        if kind == "m":
            from devkit_docs.features.documents.services.content import interactions
            from devkit_docs.features.documents.services.matrix import detail as matrix_detail

            index, files = capture_index(root)
            with index.problems_on_refusal():
                rows = interactions(index, project(index, _ALL, files=files), files)
                return matrix_detail(rows, handle, offset, limit), index.problems
        if kind == "c":
            from devkit_docs.features.documents.services.graph_changes import detail as change_detail
            from devkit_docs.features.documents.services.graph_changes import selection, stale
            from devkit_docs.features.documents.usecases.graph_changes import compare

            staged, view = selection(handle)
            try:
                return compare(
                    root,
                    view,
                    staged,
                    lambda changes, before, after: change_detail(
                        changes, before, after, staged, view, handle, offset, limit
                    ),
                )
            except ArgumentError as exc:
                if list(exc.target_files) != ["--namespace"]:
                    raise
                # The handle names a namespace that is not registered. This command has no option to correct.
                refusal = stale(staged, View(history=view.history))
                vars(refusal)["notices"] = getattr(exc, "notices", ())
                raise refusal from exc
        raise ArgumentError(
            "The graph handle is unknown.",
            target_files=["HANDLE"],
            fix=f"Copy a handle from {devkit_command('docs graph paths ID')} or {devkit_command('docs graph changes')}.",
        )
