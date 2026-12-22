"""Read-only document graph commands."""

from __future__ import annotations

import shlex
from collections.abc import Callable
from typing import Any

import click
from devkit.advisory import AdvisoryError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    echo_page,
    exit_on_warnings,
    fields_line,
    is_json,
    render_json,
    resolve_root,
    sentinel,
)

from devkit_docs.adapters.cli import COMMAND
from devkit_docs.features.documents.cli.commands import NAMESPACE, OFFSET, WORKSPACE
from devkit_docs.features.documents.models.graph import DEFAULT_LIMIT, MAX_HOPS, MAX_LIMIT, View
from devkit_docs.features.documents.usecases.graph import (
    GraphDetailUseCase,
    GraphPathsUseCase,
    GraphQueryUseCase,
    GraphResult,
    GraphSchemaUseCase,
)

HISTORY = click.option("--history", is_flag=True, help="Include historical documents")
LIMIT = click.option(
    "--limit", "-n", type=int, default=DEFAULT_LIMIT, show_default=True, help=f"Maximum results (1 to {MAX_LIMIT})"
)


@click.group(name="graph")
def graph_cmd() -> None:
    """Trace citations and inspect their sources. Start with graph schema."""


@graph_cmd.command(name="schema")
@WORKSPACE
@FORMAT_OPTION
@boundary
def schema_cmd(workspace_root: str | None, output_format: str) -> None:
    """Show the graph vocabulary, supported Cypher, limits and runnable examples."""
    if workspace_root is not None:
        resolve_root(workspace_root)
    schema = GraphSchemaUseCase().execute()
    if is_json(output_format):
        echo_json(schema)
        return
    for label in schema["labels"]:
        click.echo(sentinel("LABEL", label, properties=",".join(schema["properties"][label])))
    click.echo(
        sentinel(
            "RELATIONSHIPS",
            ",".join(schema["relationships"]),
            properties=",".join(schema["properties"]["relationships"]),
        )
    )
    click.echo(fields_line("FILTERS", **schema["filters"]))
    click.echo(fields_line("DIRECTIONS", **schema["directions"]))
    click.echo(fields_line("LIMITS", **schema["limits"]))
    click.echo(sentinel("CYPHER", schema["grammar"]))
    for example in schema["examples"]:
        args = [example["statement"], "--params", render_json(example["params"])]
        click.echo(f"[EXAMPLE_CMD: {COMMAND} graph query {shlex.join(args)}]")


def _run(execute: Callable[[], GraphResult], output_format: str, render: Callable[[dict[str, Any]], None]) -> None:
    try:
        data, notices = execute()
    except AdvisoryError as exc:
        echo_notices(getattr(exc, "notices", ()))
        raise
    if is_json(output_format):
        echo_json({**data, "notices": [notice.to_dict() for notice in notices]})
    else:
        render(data)
    echo_notices(notices)
    exit_on_warnings(notices)


def _endpoint(document: str, fragment: str | None) -> str:
    return document if fragment is None else f"{document}#{fragment}"


def _echo_paths(data: dict[str, Any]) -> None:
    # Keep long, copyable handles on the hop only. Ordinals are local to this text response.
    numbers = {hop["handle"]: str(i) for i, hop in enumerate(data["hops"], 1)}
    for hop in data["hops"]:
        ordinal = numbers[hop["handle"]]
        if hop.get("omitted"):
            click.echo(sentinel("HOP", ordinal, **hop))
            continue
        errors = {key: hop[key] for key in ("reason", "rule_error", "proposed") if hop[key]}
        click.echo(
            sentinel(
                "HOP",
                ordinal,
                handle=hop["handle"],
                source=_endpoint(hop["source"], hop["source_rule"]),
                relation=hop["relation"],
                target=_endpoint(hop["target"], hop["fragment"]),
                count=hop["count"],
                source_path=hop["source_path"],
                target_path=hop["target_path"],
                **errors,
            )
        )
    for path in data["paths"]:
        click.echo(sentinel("PATH", ",".join(numbers[key] for key in path)))
    click.echo(fields_line("SUMMARY", paths=len(data["paths"]), hops=len(data["hops"]), truncated=data["truncated"]))


@graph_cmd.command(name="paths")
@click.argument("seed", metavar="ID")
@click.option("--direction", default="out", show_default=True, help="out follows authored links, in finds citations")
@click.option("--depth", type=int, default=1, show_default=True, help=f"Maximum hops (1 to {MAX_HOPS})")
@NAMESPACE
@HISTORY
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def paths_cmd(
    seed: str,
    direction: str,
    depth: int,
    namespace: str | None,
    history: bool,
    limit: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Trace ID or CAP-X#slug. A rule filters the first hop only. Expand a hop with graph detail HANDLE."""
    root = resolve_root(workspace_root)
    view = View(namespace, history)
    _run(lambda: GraphPathsUseCase().execute(root, view, seed, direction, depth, limit), output_format, _echo_paths)


@graph_cmd.command(name="detail")
@click.argument("handle")
@OFFSET
@NAMESPACE
@HISTORY
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def detail_cmd(
    handle: str,
    offset: int,
    namespace: str | None,
    history: bool,
    limit: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Page a hop's source locations using the same --namespace and --history as graph paths."""
    root = resolve_root(workspace_root)
    view = View(namespace, history)

    def render(data: dict[str, Any]) -> None:
        for item in data["occurrences"]:
            click.echo(fields_line("OCCURRENCE", **{key: value for key, value in item.items() if value is not None}))
        args = ["graph", "detail", handle, "--limit", str(limit)]
        if namespace is not None:
            args.extend(["--namespace", namespace])
        if history:
            args.append("--history")
        if workspace_root is not None:
            args.extend(["-w", workspace_root])
        click.echo(fields_line("SUMMARY", truncated=data["truncated"]))
        echo_page(COMMAND, data["total"], offset, limit, len(data["occurrences"]), args)

    _run(lambda: GraphDetailUseCase().execute(root, view, handle, offset, limit), output_format, render)


@graph_cmd.command(name="query")
@click.argument("statement")
@click.option("--params", default="{}", help="Bind $parameters with a JSON object of scalar values")
@NAMESPACE
@HISTORY
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def query_cmd(
    statement: str,
    params: str,
    namespace: str | None,
    history: bool,
    limit: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Run one read-only Cypher statement. Requires devkit-docs[graph]. See graph schema."""
    root = resolve_root(workspace_root)
    view = View(namespace, history)

    def render(data: dict[str, Any]) -> None:
        click.echo(sentinel("COLUMNS", ",".join(data["columns"])))
        for row in data["rows"]:
            click.echo(fields_line("ROW", **row))
        click.echo(fields_line("SUMMARY", rows=len(data["rows"]), truncated=data["truncated"]))

    _run(lambda: GraphQueryUseCase().execute(root, view, statement, params, limit), output_format, render)


def _echo_change(name: str, item: dict[str, Any]) -> None:
    fields = {}
    for key, value in item.items():
        if value is None:
            continue
        if key in ("before", "after"):
            fields.update({f"{key}_{k}": v for k, v in value.items() if v is not None})
        else:
            fields[key] = value
    click.echo(fields_line(name, **fields))


@graph_cmd.command(name="changes")
@click.option("--staged", is_flag=True, help="Compare HEAD to the commit index instead of the working tree")
@click.option("--refresh", is_flag=True, help="Rebuild and save the full HEAD baseline when storage is safe")
@click.option("--check", is_flag=True, help="Verify both projections and all groups against clean builds")
@click.option("--detail", metavar="HANDLE", help="Page the paired citations of one change in the same view")
@OFFSET
@NAMESPACE
@HISTORY
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def changes_cmd(
    staged: bool,
    refresh: bool,
    check: bool,
    detail: str | None,
    offset: int,
    namespace: str | None,
    history: bool,
    limit: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Review citation changes since HEAD. Choose at most one of --refresh, --check and --detail."""
    from devkit_docs.features.documents.usecases.graph_changes import GraphChangesUseCase

    root = resolve_root(workspace_root)

    def execute() -> GraphResult:
        return GraphChangesUseCase().execute(
            root,
            View(namespace, history),
            staged=staged,
            refresh=refresh,
            check=check,
            detail=detail,
            offset=offset,
            limit=limit,
        )

    def render(data: dict[str, Any]) -> None:
        key, name = ("groups", "CHANGE") if detail is None else ("occurrences", "OCCURRENCE")
        for item in data[key]:
            _echo_change(name, item)
        keys = ("before_id", "after_id", "staged", "namespace", "history", "handle", "truncated")
        click.echo(fields_line("SUMMARY", **{key: data[key] for key in keys if key in data}))
        args = ["graph", "changes", "--limit", str(limit)]
        for flag, enabled in (("--staged", staged), ("--refresh", refresh), ("--check", check), ("--history", history)):
            if enabled:
                args.append(flag)
        for option, value in (("--detail", detail), ("--namespace", namespace), ("-w", workspace_root)):
            if value is not None:
                args.extend([option, value])
        echo_page(COMMAND, data["total"], offset, limit, len(data[key]), args)

    _run(execute, output_format, render)
