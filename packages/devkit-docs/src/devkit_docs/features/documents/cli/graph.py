"""Read-only document graph commands."""

from __future__ import annotations

import shlex
from collections import defaultdict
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
    """Trace citations and UX interactions. Start with graph schema."""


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
    citations = [relation for relation in schema["relationships"] if relation not in schema["properties"]]
    properties = ",".join(schema["properties"]["relationships"])
    click.echo(sentinel("RELATIONSHIPS", ",".join(citations), properties=properties))
    for relation in schema["relationships"]:
        if relation in schema["properties"]:
            click.echo(sentinel("RELATIONSHIPS", relation, properties=",".join(schema["properties"][relation])))
    click.echo(sentinel("MATRICES", ",".join(schema["matrices"]), seed="UX", option="--matrix"))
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


def _echo_paths(data: dict[str, Any], direction: str) -> None:
    # Keep long, copyable handles on the hop only. Ordinals are local to this text response.
    numbers = {hop["handle"]: str(i) for i, hop in enumerate(data["hops"], 1)}
    paths: dict[str, set[str]] = defaultdict(set)
    for hop in data["hops"]:
        for side in ("source", "target"):
            if path := hop.get(f"{side}_path"):
                paths[hop[side]].add(path)
    shown: set[str] = set()
    for hop in data["hops"]:
        ordinal = numbers[hop["handle"]]
        if hop.get("omitted"):
            click.echo(sentinel("HOP", ordinal, **hop))
            continue
        errors = {key: hop[key] for key in ("reason", "rule_error", "proposed") if hop[key]}
        locations = {}
        for side in ("source", "target"):
            path = hop[f"{side}_path"]
            if path and (path not in shown or len(paths[hop[side]]) > 1):
                locations[f"{side}_path"] = path
                shown.add(path)
        click.echo(
            sentinel(
                "HOP",
                ordinal,
                handle=hop["handle"],
                source=_endpoint(hop["source"], hop["source_rule"]),
                relation=hop["relation"],
                target=_endpoint(hop["target"], hop["fragment"]),
                count=hop["count"],
                **locations,
                **errors,
            )
        )
    for path in data["paths"]:
        click.echo(sentinel("PATH", ",".join(numbers[key] for key in path)))
    click.echo(
        fields_line(
            "SUMMARY",
            paths=len(data["paths"]),
            hops=len(data["hops"]),
            direction=direction,
            truncated=data["truncated"],
        )
    )


def _page_args(command: list[str], limit: int, view: View, workspace_root: str | None) -> list[str]:
    args = [*command, "--limit", str(limit)]
    if view.namespace is not None:
        args.extend(["--namespace", view.namespace])
    if view.history:
        args.append("--history")
    if workspace_root is not None:
        args.extend(["-w", workspace_root])
    context = click.get_current_context()
    if context.get_parameter_source("output_format") == click.core.ParameterSource.COMMANDLINE:
        args.extend(["--format", context.params["output_format"]])
    return args


def _echo_matrix(data: dict[str, Any], args: list[str]) -> None:
    routes = []
    seed_field = "source" if data["direction"] == "out" else "target"
    for record in data["routes"]:
        route = record.copy()
        if route.get(seed_field) == data["seed"]:
            del route[seed_field]
        if "coordinate" in route and route["coordinate"] == route["steps"]:
            del route["steps"]
        routes.append(route)
    shared = {}
    if len(routes) > 1:
        # Omitted entries lack the route fields, so they never inherit another route's facts.
        for key, value in routes[0].items():
            if key not in ("count", "handle", "omitted") and all(key in r and r[key] == value for r in routes[1:]):
                shared[key] = value
    click.echo(sentinel("MATRIX", data["matrix"], seed=data["seed"], direction=data["direction"]))
    if shared:
        click.echo(fields_line("SHARED", **shared))
    for route in routes:
        click.echo(fields_line("ROUTE", **{key: value for key, value in route.items() if key not in shared}))
    click.echo(fields_line("SUMMARY", truncated=data["truncated"]))
    echo_page(COMMAND, data["total"], data["offset"], data["limit"], len(routes), args)


@graph_cmd.command(name="paths")
@click.argument("seed", metavar="ID")
@click.option("--direction", default="out", show_default=True, help="out follows authored links, in finds citations")
@click.option("--depth", type=int, help=f"Maximum citation hops (1 to {MAX_HOPS}, default 1)")
@click.option("--matrix", help="List UX routes by element-action or step-element, without --depth")
@click.option("--offset", type=int, default=0, show_default=True, help="Matrix routes to skip")
@NAMESPACE
@HISTORY
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def paths_cmd(
    seed: str,
    direction: str,
    depth: int | None,
    matrix: str | None,
    offset: int,
    namespace: str | None,
    history: bool,
    limit: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Trace ID or CAP-X#slug. A rule filters the first hop only. Expand a hop or route with graph detail HANDLE."""
    root = resolve_root(workspace_root)
    view = View(namespace, history)

    def render(data: dict[str, Any]) -> None:
        if matrix is None:
            _echo_paths(data, direction)
            return
        command = ["graph", "paths", seed, "--direction", direction, "--matrix", matrix]
        _echo_matrix(data, _page_args(command, limit, view, workspace_root))

    _run(
        lambda: GraphPathsUseCase().execute(root, view, seed, direction, depth, limit, matrix=matrix, offset=offset),
        output_format,
        render,
    )


def _echo_occurrence(item: dict[str, Any]) -> None:
    if "cells" not in item:
        click.echo(fields_line("OCCURRENCE", **{key: value for key, value in item.items() if value is not None}))
        return
    locator = {key: item[key] for key in ("source", "path", "line", "start", "end", "occurrence")}
    columns = ("trigger", "step", "from", "to", "target", "capability", "feedback")
    cells: dict[str, str] = dict(zip(columns, item["cells"], strict=False))
    for index, cell in enumerate(item["cells"][len(columns) :], len(columns) + 1):
        cells[f"cell_{index}"] = cell
    click.echo(fields_line("OCCURRENCE", **locator, **cells))
    for name, bindings in (
        ("ITEM", [item["item"]]),
        ("STEP", item["steps"]),
        ("TARGET_BINDING", [item["target"]]),
        ("CAPABILITY", item["capabilities"]),
    ):
        for binding in bindings:
            fields = {key: value for key, value in binding.items() if value is not None and key != "text"}
            if not binding["written"] or binding["written"].strip("`") in (binding["id"], binding["key"]):
                del fields["written"]
            click.echo(fields_line(name, **fields))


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
    """Page hop or matrix evidence using the same --namespace and --history as graph paths."""
    root = resolve_root(workspace_root)
    view = View(namespace, history)

    def render(data: dict[str, Any]) -> None:
        if "matrix" in data:
            click.echo(sentinel("MATRIX", data["matrix"], seed=data["seed"], direction=data["direction"]))
        for item in data["occurrences"]:
            _echo_occurrence(item)
        args = _page_args(["graph", "detail", handle], limit, view, workspace_root)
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
