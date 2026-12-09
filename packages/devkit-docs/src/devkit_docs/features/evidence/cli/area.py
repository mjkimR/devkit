"""``devkit docs area AREA``: the computed status rollup of one capability area (``ADR-area-rollup``,
``CAP-DOCS-document-lookup`` section 3.8).

Text output, one sentinel per line:

- ``[AREA_SUMMARY: <area> caps= active= planned= rules= planned_rules= partial_rules= docs= adrs= ops= blockers=]``
  (``blockers`` ``-`` without ``--blockers``);
- ``[AREA_CAP: <CAP ID> status= rules= planned= partial= linked= unlinked= entrypoints= active_work=]`` per area
  capability, by ID (``linked``/``unlinked`` ``-`` without ``--with-evidence``, ``active_work`` ``-`` without
  ``--active-work`` or without work);
- ``[AREA_DOC: <ID> kind= status= active_work= path=]`` per other area document, in kind, then ID order;
- ``[AREA_DECISION: <ADR ID> status= traces= planned_traces= stale_traces= path=]`` per related accepted decision;
- ``[AREA_OPS: <OPS ID> status= path=]`` per related operations document;
- with ``--blockers``, ``[AREA_BLOCKER: <blocker ID> kind= doc=<document ID> source= summary=]`` per blocker and area
  document it attaches to, by document ID, then blocker ID.

JSON: one object ``{"area", "summary", "capabilities", "documents", "decisions", "operations", "blockers",
"notices"}``; ``summary.blockers`` and ``blockers`` are ``null`` without ``--blockers``, else the count and a list of
``{"id", "kind", "summary", "source", "documents"}`` ordered by ID. Exit ``0``
when the rollup is produced; ``2`` for ``DOCS_AREA_UNKNOWN`` or an argument error; warnings ``1`` under ``--strict``,
notices never.
"""

from __future__ import annotations

import click
from devkit.advisory import AdvisoryError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_warnings,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_docs.features.documents import WorkItem
from devkit_docs.features.evidence.usecases.area import AreaRollupUseCase


def _work(items: tuple[WorkItem, ...] | None) -> str | None:
    return ",".join(item.id for item in items) if items else None


@click.command(name="area")
@click.argument("area", metavar="AREA")
@click.option(
    "--with-evidence",
    "with_evidence",
    is_flag=True,
    help="Add each capability's linked and unlinked rule counts (runs the evidence sources of the area)",
)
@click.option(
    "--active-work",
    "active_work",
    is_flag=True,
    help="Add the active proposals and specs targeting each area document (asks the active-work providers)",
)
@click.option(
    "--blockers",
    "blockers",
    is_flag=True,
    help="Add the blockers holding each area document (asks the blocker providers)",
)
@click.option("--namespace", default=None, help="Read this namespace and the global documents; global reads only those")
@click.option("--all-namespaces", is_flag=True, help="Read every namespace")
@workspace_option()
@FORMAT_OPTION
@boundary
def area_cmd(
    area: str,
    with_evidence: bool,
    active_work: bool,
    blockers: bool,
    namespace: str | None,
    all_namespaces: bool,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Roll up one capability area: its capabilities with rule-status counts, its other documents, the accepted
    decisions whose references or Decision Outcome traces name them, and the related operations guides.

    AREA matches the frontmatter area exactly (case-insensitive). Computed from the document index on each call;
    nothing is written. --with-evidence runs the area's evidence sources; --active-work asks the active-work providers;
    --blockers asks the blocker providers.
    """
    try:
        rollup = AreaRollupUseCase().execute(
            resolve_root(workspace_root),
            area,
            with_evidence=with_evidence,
            active_work=active_work,
            blockers=blockers,
            namespace=namespace,
            all_namespaces=all_namespaces,
        )
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json(
            {
                "area": rollup.area,
                "summary": rollup.summary,
                "capabilities": [row.to_dict() for row in rollup.capabilities],
                "documents": [row.to_dict() for row in rollup.documents],
                "decisions": [row.to_dict() for row in rollup.decisions],
                "operations": [
                    {"id": document.id, "status": document.status, "path": document.path}
                    for document in rollup.operations
                ],
                "blockers": None if rollup.blockers is None else [blocker.to_dict() for blocker in rollup.blockers],
                "notices": [notice.to_dict() for notice in rollup.notices],
            }
        )
    else:
        click.echo(sentinel("AREA_SUMMARY", rollup.area, **rollup.summary))
        for row in rollup.capabilities:
            click.echo(
                sentinel(
                    "AREA_CAP",
                    row.document.id,
                    status=row.document.status,
                    rules=row.rules,
                    planned=row.planned,
                    partial=row.partial,
                    linked=row.linked,
                    unlinked=row.unlinked,
                    entrypoints=row.entrypoints,
                    active_work=_work(row.active_work),
                )
            )
        for row in rollup.documents:
            document = row.document
            click.echo(
                sentinel(
                    "AREA_DOC",
                    document.id,
                    kind=document.kind,
                    status=document.status,
                    active_work=_work(row.active_work),
                    path=document.path,
                )
            )
        for row in rollup.decisions:
            click.echo(
                sentinel(
                    "AREA_DECISION",
                    row.document.id,
                    status=row.document.status,
                    traces=row.traces,
                    planned_traces=row.planned_traces,
                    stale_traces=row.stale_traces,
                    path=row.document.path,
                )
            )
        for document in rollup.operations:
            click.echo(sentinel("AREA_OPS", document.id, status=document.status, path=document.path))
        held = [(document, blocker) for blocker in rollup.blockers or () for document in blocker.documents]
        for document, blocker in sorted(held, key=lambda pair: (pair[0], pair[1].id)):
            click.echo(
                sentinel(
                    "AREA_BLOCKER",
                    blocker.id,
                    kind=blocker.kind,
                    doc=document,
                    source=blocker.source,
                    summary=blocker.summary,
                )
            )
    echo_notices(rollup.notices)
    exit_on_warnings(rollup.notices)
