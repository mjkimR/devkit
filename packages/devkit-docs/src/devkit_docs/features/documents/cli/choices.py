"""The on-demand scoped choice reader."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

import click
from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    echo_page,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
)

from devkit_docs.adapters.cli import COMMAND
from devkit_docs.features.documents.cli.batch import Outcome, batch_option, emit, requests
from devkit_docs.features.documents.cli.commands import ALL_NAMESPACES, LIMIT, NAMESPACE, OFFSET, WORKSPACE
from devkit_docs.features.documents.usecases.choices import ChoiceRequest, ChoicesResult, ChoicesUseCase


@click.command(name="choices")
@batch_option(help="One nonempty JSON array of independent requests")
@click.option("--owner", "owners", multiple=True, help="Feature or invariant ID, alias or direction record")
@click.option("--subject", help="Exact subject key")
@click.option("--area", help="Feature or subject area")
@click.option("--mode", "modes", metavar="KEY", multiple=True, help="Explain choices for one concrete mode")
@click.option("--path", "paths", metavar="FILE", multiple=True, help="Match a workspace file with --mode (repeatable)")
@NAMESPACE
@ALL_NAMESPACES
@click.option("--text", is_flag=True, help="Include the exact selected passages")
@LIMIT
@OFFSET
@WORKSPACE
@FORMAT_OPTION
@boundary
def choices_cmd(
    batch: tuple[str, ...],
    owners: tuple[str, ...],
    subject: str | None,
    area: str | None,
    modes: tuple[str, ...],
    paths: tuple[str, ...],
    namespace: str | None,
    all_namespaces: bool,
    text: bool,
    limit: int,
    offset: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Show declared choices by owner, subject, area, namespace or file.

    With --path, optionally add a feature --owner to include its adopted choices.
    """
    if batch:
        selections = requests(
            batch,
            {
                "owner": str,
                "subject": str,
                "area": str,
                "mode": str,
                "paths": list,
                "all_namespaces": bool,
                "text": bool,
            },
            ChoiceRequest,
        )
    else:
        if paths and len(owners) > 1:
            raise ArgumentError(
                "A path query accepts at most one feature owner",
                target_files=["--owner"],
                fix="Use one --owner per path query or omit --owner",
            )
        owner = owners[-1] if owners else None
        if len(modes) > 1:
            raise ArgumentError(
                "Expected at most one mode",
                target_files=["--mode"],
                fix="Run a separate query for each --mode KEY",
            )
        mode = modes[0] if modes else None
        selections = [
            ChoiceRequest(
                owner=owner,
                subject=subject,
                area=area,
                mode=mode,
                paths=paths,
                namespace=namespace,
                all_namespaces=all_namespaces,
                text=text,
                limit=limit,
                offset=offset,
            )
        ]

    results = ChoicesUseCase().execute(resolve_root(workspace_root), selections)
    if batch:
        outcomes: list[Outcome] = [
            result if isinstance(result, AdvisoryError) else (_data(request, result), result.notices)
            for request, result in zip(selections, results, strict=True)
        ]
        emit(outcomes, lambda position, data: _render(selections[position - 1], data, workspace_root))
        return
    result = results[0]
    if isinstance(result, AdvisoryError):
        raise result
    data = _data(selections[0], result)
    if is_json(output_format):
        echo_json({**data, "notices": [notice.to_dict() for notice in result.notices]})
    else:
        _render(selections[0], data, workspace_root)
    echo_notices(result.notices)
    exit_on_warnings(result.notices)


def _data(request: ChoiceRequest, result: ChoicesResult) -> dict[str, Any]:
    return {
        "total": result.total,
        "offset": request.offset,
        "limit": request.limit,
        "items": [item.fields(request.text) for item in result.items],
        **({"purposes": [asdict(edge) for edge in result.purposes]} if request.mode is not None else {}),
        "consumers": [asdict(consumer) for consumer in result.consumers],
    }


def _render(request: ChoiceRequest, data: dict[str, Any], workspace_root: str | None) -> None:
    items = data["items"]
    for position, row in enumerate(items, 1):
        reasons = row.pop("reasons", None)
        click.echo(fields_line("CHOICE", **row))
        if isinstance(reasons, list):
            for reason in reasons:
                click.echo(fields_line("MATCH", row=position, **reason))
    for edge in data.get("purposes", ()):
        click.echo(fields_line("PURPOSE", **edge))
    for consumer in data["consumers"]:
        click.echo(fields_line("CONSUMER", **consumer))
    args = ["choices", "--limit", str(request.limit)]
    for key, value in (
        ("--owner", request.owner),
        ("--subject", request.subject),
        ("--area", request.area),
        ("--mode", request.mode),
        ("--namespace", request.namespace),
        ("-w", workspace_root),
    ):
        if value is not None:
            args.extend([key, value])
    for path in request.paths:
        args.extend(["--path", path])
    if request.all_namespaces:
        args.append("--all-namespaces")
    if request.text:
        args.append("--text")
    echo_page(COMMAND, data["total"], request.offset, request.limit, len(items), args)
