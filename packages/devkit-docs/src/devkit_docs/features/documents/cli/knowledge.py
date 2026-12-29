"""Topic counts and exact spelling lookup."""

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
from devkit_docs.features.documents.usecases.knowledge import BrowseKnowledgeUseCase


def _browse(
    overview: bool,
    namespace: str | None,
    all_namespaces: bool,
    offset: int,
    limit: int,
    workspace_root: str | None,
    output_format: str,
    spelling: str | None = None,
    topic: str | None = None,
) -> None:
    result = BrowseKnowledgeUseCase().execute(
        resolve_root(workspace_root),
        overview=overview,
        namespace=namespace,
        all_namespaces=all_namespaces,
        offset=offset,
        limit=limit,
        spelling=spelling,
        topic=topic,
    )
    rows = [asdict(row) for row in result.rows]
    if is_json(output_format):
        echo_json(
            {
                "topics" if overview else "terms": rows,
                "total": result.total,
                "limit": limit,
                "offset": offset,
                "namespace": result.scope.selection.name,
                "notices": [item.to_dict() for item in result.notices],
            }
        )
    else:
        for row in rows:
            if not result.scope.namespaces:
                row.pop("namespace")
            click.echo(fields_line("TOPIC" if overview else "TERM", **row))
        args = ["knowledge" if overview else "terms"]
        if spelling is not None:
            # echo_page appends options after the positional argument. Preserve its whole tokens.
            args.append(spelling.lstrip("-"))
        if topic is not None:
            args.extend(["--topic", topic])
        args.extend(result.scope.args(namespace, all_namespaces))
        if workspace_root is not None:
            args.extend(["-w", workspace_root])
        args.extend(["--limit", str(limit)])
        echo_page(COMMAND, result.total, offset, limit, len(rows), args)
    echo_notices(result.notices)
    exit_on_warnings(result.notices)


@click.command(name="knowledge")
@NAMESPACE
@ALL_NAMESPACES
@LIMIT
@OFFSET
@WORKSPACE
@FORMAT_OPTION
@boundary
def knowledge_cmd(
    namespace: str | None, all_namespaces: bool, limit: int, offset: int, workspace_root: str | None, output_format: str
) -> None:
    """Count Knowledge pages and glossary entries by namespace and topic."""
    _browse(True, namespace, all_namespaces, offset, limit, workspace_root, output_format)


@click.command(name="terms")
@click.argument("spelling", required=False)
@click.option("--topic", help="Restrict senses to this exact topic directory")
@NAMESPACE
@ALL_NAMESPACES
@LIMIT
@OFFSET
@WORKSPACE
@FORMAT_OPTION
@boundary
def terms_cmd(
    spelling: str | None,
    topic: str | None,
    namespace: str | None,
    all_namespaces: bool,
    limit: int,
    offset: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """List Knowledge senses, optionally matching a whole SPELLING."""
    _browse(False, namespace, all_namespaces, offset, limit, workspace_root, output_format, spelling, topic)
