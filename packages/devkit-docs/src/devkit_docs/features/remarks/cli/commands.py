"""``devkit docs remarks``: add, list and renew volatile remarks (``CAP-DOCS-volatile-remarks``).

Text output, one sentinel per line:

- ``add``: ``[REMARK_ADDED: <remark-id> area=<directory> path=<path>]``; JSON ``{"id", "area", "path", "notices"}``;
- ``list``: ``[REMARK: <remark-id> area= kind= targets= signals= renewals= path=]`` per remark, by area, then ID,
  ``targets`` and ``signals`` comma-joined (``-`` without signals), or ``[OK: remarks=0]``; JSON
  ``{"remarks": [...], "notices": [...]}``;
- ``renew``: ``[REMARK_RENEWED: <remark-id> renewals= path=]`` per remark, with ``dry_run=yes`` under ``--dry-run``;
  JSON ``{"remarks": [{"id", "renewals", "path", "dry_run"}], "notices": [...]}``.

Exit ``0`` on success; ``2`` for ``REMARK_INPUT_INVALID``, ``DOCS_AREA_UNKNOWN`` (``add``) or an argument error;
``REMARK_INVALID`` warnings ``1`` under ``--strict``. Signals never change an exit code.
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
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_docs.features.remarks.models.remark import KINDS, SIGNALS
from devkit_docs.features.remarks.usecases.add import AddRemarkUseCase
from devkit_docs.features.remarks.usecases.listing import ListRemarksUseCase
from devkit_docs.features.remarks.usecases.renew import RenewRemarksUseCase


def _joined(values: list[str]) -> str | None:
    return ",".join(values) if values else None


@click.group(name="remarks")
def remarks_cmd() -> None:
    """Volatile remarks: situational facts kept as one file per remark under <docs-root>/remarks/<area>/."""


@remarks_cmd.command(name="add")
@click.argument("area", metavar="AREA")
@click.option("--kind", required=True, help=f"The remark kind: {', '.join(KINDS)}")
@click.option(
    "--target", "targets", multiple=True, required=True, help="A document or rule ID the remark concerns (repeatable)"
)
@click.option("--slug", required=True, help="The slug ending the remark ID: [a-z0-9]+(-[a-z0-9]+)*")
@click.option("--body", required=True, help="The remark text")
@click.option(
    "--anchor",
    "anchors",
    multiple=True,
    help="A workspace-relative (or absolute) path of a file in the workspace the remark concerns (repeatable)",
)
@click.option("--tracked-by", "tracked_by", default=None, help="The document ID of the issue that tracks the fact")
@click.option("--valid-while", "valid_while", default=None, help="One line saying while the fact holds")
@click.option("--namespace", default=None, help="Write under this namespace's docs root; global writes under docs/")
@workspace_option()
@FORMAT_OPTION
@boundary
def add_cmd(
    area: str,
    kind: str,
    targets: tuple[str, ...],
    slug: str,
    body: str,
    anchors: tuple[str, ...],
    tracked_by: str | None,
    valid_while: str | None,
    namespace: str | None,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Write one remark of AREA: <docs-root>/remarks/<area>/<YYYYMMDDTHHMMSSZ>-<8 hex>-<slug>.md.

    Targets and --tracked-by must resolve; body IDs are not checked. Nothing is written when an input fails.
    """
    try:
        added = AddRemarkUseCase().execute(
            resolve_root(workspace_root),
            area,
            kind=kind,
            targets=targets,
            slug=slug,
            body=body,
            anchors=anchors,
            tracked_by=tracked_by,
            valid_while=valid_while,
            namespace=namespace,
        )
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json(added.to_dict())
    else:
        click.echo(sentinel("REMARK_ADDED", added.id, area=added.area, path=added.path))
    echo_notices(added.notices)
    exit_on_warnings(added.notices)


@remarks_cmd.command(name="list")
@click.argument("area", metavar="[AREA]", required=False)
@click.option("--kind", type=click.Choice(KINDS), default=None, help="Keep only remarks of this kind")
@click.option("--signal", type=click.Choice(SIGNALS), default=None, help="Keep only remarks carrying this signal")
@click.option("--namespace", default=None, help="Read this namespace and the global remarks; global reads only those")
@click.option("--all-namespaces", is_flag=True, help="Read every namespace")
@workspace_option()
@FORMAT_OPTION
@boundary
def list_cmd(
    area: str | None,
    kind: str | None,
    signal: str | None,
    namespace: str | None,
    all_namespaces: bool,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """List the remarks of AREA (every area without it) with their signals, by area, then ID.

    Signals are computed on each call and never change the exit code; nothing is written.
    """
    try:
        report = ListRemarksUseCase().execute(
            resolve_root(workspace_root),
            area,
            kind=kind,
            signal=signal,
            namespace=namespace,
            all_namespaces=all_namespaces,
        )
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json(
            {
                "remarks": [view.to_dict() for view in report.remarks],
                "notices": [notice.to_dict() for notice in report.notices],
            }
        )
    elif not report.remarks:
        click.echo(fields_line("OK", remarks=0))
    else:
        for view in report.remarks:
            remark = view.remark
            click.echo(
                sentinel(
                    "REMARK",
                    remark.id,
                    area=remark.area,
                    kind=remark.kind,
                    targets=_joined(list(remark.targets)),
                    signals=_joined(view.signal_names),
                    renewals=remark.renewals,
                    path=remark.path,
                )
            )
    echo_notices(report.notices)
    exit_on_warnings(report.notices)


@remarks_cmd.command(name="renew")
@click.argument("remark_ids", metavar="REMARK-ID...", nargs=-1, required=True)
@click.option("--dry-run", "dry_run", is_flag=True, help="Validate and report without writing")
@workspace_option()
@FORMAT_OPTION
@boundary
def renew_cmd(remark_ids: tuple[str, ...], dry_run: bool, workspace_root: str | None, output_format: str) -> None:
    """Record that each named remark was re-verified: refresh its anchor digests and count the renewal.

    A handed-off PROP-<slug> in targets or tracked_by becomes its SPEC-<slug>; the body is kept byte-identical.
    Nothing is written when any named remark fails.
    """
    try:
        report = RenewRemarksUseCase().execute(resolve_root(workspace_root), remark_ids, dry_run=dry_run)
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json(report.to_dict())
    else:
        for remark in report.remarks:
            extra = {"dry_run": True} if remark.dry_run else {}
            click.echo(sentinel("REMARK_RENEWED", remark.id, renewals=remark.renewals, path=remark.path, **extra))
    echo_notices(report.notices)
    exit_on_warnings(report.notices)
