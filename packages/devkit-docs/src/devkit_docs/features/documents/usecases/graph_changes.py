"""Review one captured HEAD and candidate, optionally verifying all evidence before paging."""

from __future__ import annotations

from pathlib import Path

from devkit.advisory import Actor, AdvisoryError, Retry
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.errors import ConfigError

from devkit_docs.features.documents.models.graph import DEFAULT_LIMIT, Graph, View
from devkit_docs.features.documents.repositories import graph_cache
from devkit_docs.features.documents.repositories.graph_inputs import Snapshot, capture
from devkit_docs.features.documents.repositories.graph_projection import Projection
from devkit_docs.features.documents.services.graph_changes import groups, page
from devkit_docs.features.documents.services.namespaces import namespace_resolver, require
from devkit_docs.features.documents.usecases.graph import GraphResult, _check_limit


def _projection(root: Path, snapshot: Snapshot, side: str) -> Projection:
    try:
        return Projection(root, snapshot.files, snapshot.config, namespace_resolver, require)
    except ConfigError as exc:
        exc.message = f"{side}: {exc.message}"
        raise


def _mismatch(side: str) -> AdvisoryError:
    return AdvisoryError(
        f"Document graph verification disagrees with a clean build for {side}.",
        code="DOCS_GRAPH_MISMATCH",
        actor=Actor.DEVELOPER,
        fix="Report the discrepancy with the command and input revisions. Retry --check after repair.",
    )


def _verify(
    root: Path, snapshot: Snapshot, side: str, projection: Projection, graph: Graph
) -> tuple[Projection, Graph]:
    clean = _projection(root, snapshot, side)
    full = clean.full()
    if full != graph or [n.to_dict() for n in clean.index.problems] != [n.to_dict() for n in projection.index.problems]:
        raise _mismatch(side)
    return clean, full


class GraphChangesUseCase(BaseUseCase):
    """Compare HEAD with the working tree or commit index without updating either input."""

    def execute(
        self,
        root: Path,
        view: View,
        *,
        staged: bool = False,
        refresh: bool = False,
        check: bool = False,
        detail: str | None = None,
        offset: int = 0,
        limit: int = DEFAULT_LIMIT,
    ) -> GraphResult:
        _check_limit(limit)
        if offset < 0:
            raise ArgumentError(
                f"--offset {offset} is negative", target_files=["--offset"], fix="Pass --offset 0 or more"
            )
        if sum((refresh, check, detail is not None)) > 1:
            raise ArgumentError(
                "Incompatible graph comparison options",
                target_files=["--refresh", "--check", "--detail"],
                fix="Pass at most one of --refresh, --check and --detail HANDLE.",
            )

        head, candidate = capture(root, staged)
        side = "staged index" if staged else "working tree"
        previous = _projection(root, head, "HEAD")
        notices = list(previous.index.problems)
        try:
            current = _projection(root, candidate, side)
            notices.extend(current.index.problems)
            baseline = None if check or refresh else graph_cache.load(root, head.identity)
            if baseline is None or baseline.nodes != previous.nodes:
                baseline = previous.full()
            target = current.incremental(previous, baseline)
            unchanged = {path for path, text in head.files.items() if candidate.files.get(path) == text}
            if check:
                clean_head, before = _verify(root, head, "HEAD", previous, baseline)
                clean_candidate, after = _verify(root, candidate, side, current, target)
                if groups(baseline, target, unchanged) != groups(before, after, unchanged):
                    raise _mismatch(f"HEAD and {side} citation groups")

            changes = groups(previous.select(baseline, view), current.select(target, view), unchanged)
            if check:
                expected = groups(clean_head.select(before, view), clean_candidate.select(after, view), unchanged)
                if changes != expected:
                    raise _mismatch(f"HEAD and {side} selected citation groups")

            data = page(changes, head.identity, candidate.identity, staged, view, detail, offset, limit)
            new_head, new_candidate = capture(root, staged)
            if new_head != head or new_candidate != candidate:
                changed = "HEAD" if new_head != head else side
                raise AdvisoryError(
                    f"The {changed} input changed during document comparison.",
                    code="DOCS_GRAPH_CHANGED",
                    retry=Retry.SAFE,
                    fix=f"Wait for changes to {changed} to finish and retry the comparison.",
                )
            if refresh:
                graph_cache.save(root, head.identity, baseline)
            return data, notices
        except AdvisoryError as exc:
            vars(exc)["notices"] = tuple(notices)
            raise
