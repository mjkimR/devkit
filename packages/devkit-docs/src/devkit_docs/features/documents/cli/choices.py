"""The on-demand scoped choice reader."""

from __future__ import annotations

from dataclasses import asdict

import click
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
from devkit_docs.features.documents.cli.commands import ALL_NAMESPACES, LIMIT, NAMESPACE, OFFSET, WORKSPACE
from devkit_docs.features.documents.usecases.choices import ChoicesUseCase


@click.command(name="choices")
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
    result = ChoicesUseCase().execute(
        resolve_root(workspace_root),
        owner=owner,
        subject=subject,
        area=area,
        mode=mode,
        paths=paths,
        namespace=namespace,
        all_namespaces=all_namespaces,
        limit=limit,
        offset=offset,
    )
    items = [item.fields(text) for item in result.items]
    consumers = [asdict(consumer) for consumer in result.consumers]
    purposes = [asdict(edge) for edge in result.purposes]
    if is_json(output_format):
        echo_json(
            {
                "total": result.total,
                "offset": offset,
                "limit": limit,
                "items": items,
                **({"purposes": purposes} if mode is not None else {}),
                "consumers": consumers,
                "notices": [notice.to_dict() for notice in result.notices],
            }
        )
    else:
        for position, row in enumerate(items, 1):
            reasons = row.pop("reasons", None)
            click.echo(fields_line("CHOICE", **row))
            if isinstance(reasons, list):
                for reason in reasons:
                    click.echo(fields_line("MATCH", row=position, **reason))
        for edge in purposes:
            click.echo(fields_line("PURPOSE", **edge))
        for consumer in consumers:
            click.echo(fields_line("CONSUMER", **consumer))
        args = ["choices", "--limit", str(limit)]
        for key, value in (
            ("--owner", owner),
            ("--subject", subject),
            ("--area", area),
            ("--mode", mode),
            ("--namespace", namespace),
            ("-w", workspace_root),
        ):
            if value is not None:
                args.extend([key, value])
        for path in paths:
            args.extend(["--path", path])
        if all_namespaces:
            args.append("--all-namespaces")
        if text:
            args.append("--text")
        echo_page(COMMAND, result.total, offset, limit, len(items), args)
    echo_notices(result.notices)
    exit_on_warnings(result.notices)
