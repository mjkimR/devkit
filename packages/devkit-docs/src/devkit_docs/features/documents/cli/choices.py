"""The on-demand scoped choice reader."""

from __future__ import annotations

from dataclasses import asdict

import click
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
@click.option("--owner", help="Feature or invariant ID, alias or direction record")
@click.option("--subject", help="Exact subject key")
@click.option("--area", help="Feature or subject area")
@NAMESPACE
@ALL_NAMESPACES
@click.option("--text", is_flag=True, help="Include the exact selected passages")
@LIMIT
@OFFSET
@WORKSPACE
@FORMAT_OPTION
@boundary
def choices_cmd(
    owner: str | None,
    subject: str | None,
    area: str | None,
    namespace: str | None,
    all_namespaces: bool,
    text: bool,
    limit: int,
    offset: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Show declared choices by owner, subject, area or explicit namespace selection."""
    result = ChoicesUseCase().execute(
        resolve_root(workspace_root),
        owner=owner,
        subject=subject,
        area=area,
        namespace=namespace,
        all_namespaces=all_namespaces,
        limit=limit,
        offset=offset,
    )
    items = [item.fields(text) for item in result.items]
    consumers = [asdict(consumer) for consumer in result.consumers]
    if is_json(output_format):
        echo_json(
            {
                "total": result.total,
                "offset": offset,
                "limit": limit,
                "items": items,
                "consumers": consumers,
                "notices": [notice.to_dict() for notice in result.notices],
            }
        )
    else:
        for row in items:
            click.echo(fields_line("CHOICE", **row))
        for consumer in consumers:
            click.echo(fields_line("CONSUMER", **consumer))
        args = ["choices", "--limit", str(limit)]
        for key, value in (
            ("--owner", owner),
            ("--subject", subject),
            ("--area", area),
            ("--namespace", namespace),
            ("-w", workspace_root),
        ):
            if value is not None:
                args.extend([key, value])
        if all_namespaces:
            args.append("--all-namespaces")
        if text:
            args.append("--text")
        echo_page(COMMAND, result.total, offset, limit, len(items), args)
    echo_notices(result.notices)
    exit_on_warnings(result.notices)
