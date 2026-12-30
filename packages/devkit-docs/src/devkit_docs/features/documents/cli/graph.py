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
from devkit_docs.features.documents.cli.batch import batch_option, emit, requests
from devkit_docs.features.documents.cli.commands import NAMESPACE, OFFSET, WORKSPACE, echo_browsing_page
from devkit_docs.features.documents.models.graph import DEFAULT_LIMIT, MAX_HOPS, MAX_LIMIT, View
from devkit_docs.features.documents.models.ids import Kind, kind_of
from devkit_docs.features.documents.usecases.graph import (
    GraphPathsBatchUseCase,
    GraphPathsUseCase,
    GraphQueryUseCase,
    GraphResult,
    GraphSchemaUseCase,
    PathRequest,
)
from devkit_docs.features.documents.usecases.graph_detail import GraphDetailUseCase

HISTORY = click.option("--history", is_flag=True, help="Include historical documents, as docs list --history does")
LIMIT = click.option(
    "--limit", "-n", type=int, default=DEFAULT_LIMIT, show_default=True, help=f"Maximum results (1 to {MAX_LIMIT})"
)


@click.group(name="graph")
def graph_cmd() -> None:
    """Trace citations across documents and UX interactions.

    For a plain "who cites this", run docs refs ID --direction in. Use paths for further hops, counts, rules and UX
    routes, changes for citations that differ from HEAD, and detail for the evidence of any handle. Read schema only
    to write a query.
    """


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


def _shared(records: list[dict[str, Any]]) -> dict[str, Any]:
    """The facts equal on every record of a page. An omitted record lacks them, so it never inherits another's."""
    if len(records) < 2:
        return {}
    return {
        key: value
        for key, value in records[0].items()
        if key not in ("count", "handle", "omitted") and all(key in r and r[key] == value for r in records[1:])
    }


def _hop_fields(hop: dict[str, Any]) -> dict[str, Any]:
    if hop.get("omitted"):
        fields = {**hop, "rule_errors": ",".join(hop.get("rule_errors", ()))}
    else:
        # A failed rule has its own line. A dash stands for citations of the whole document.
        fragments = [part.get("fragment", "-") for part in hop["fragments"] if "rule_error" not in part]
        label = "entries" if kind_of(hop["target"]) is Kind.KNOWLEDGE else "rules"
        fields = {
            "handle": hop["handle"],
            "source": _endpoint(hop["source"], hop.get("source_rule")),
            "relation": hop["relation"],
            "target": hop["target"],
            label: ",".join(fragments),
            "count": hop["count"],
            "source_path": hop["source_path"],
            "target_path": hop.get("target_path"),
            "reason": hop.get("reason"),
            "proposed": hop["proposed"],
        }
    return {key: value for key, value in fields.items() if value or key == "count"}


def _echo_paths(data: dict[str, Any], direction: str, depth: int) -> None:
    # Keep long, copyable handles on the hop only. Ordinals are local to this text response.
    numbers = {hop["handle"]: str(i) for i, hop in enumerate(data["hops"], 1)}
    records = [_hop_fields(hop) for hop in data["hops"]]
    locations: dict[str, set[str]] = defaultdict(set)
    for hop in data["hops"]:
        for side in ("source", "target"):
            if path := hop.get(f"{side}_path"):
                locations[hop[side]].add(path)
    shared = _shared(records)
    if shared:
        click.echo(fields_line("SHARED", **shared))
    shown = {shared[key] for key in ("source_path", "target_path") if key in shared}
    for hop, record in zip(data["hops"], records, strict=True):
        ordinal = numbers[hop["handle"]]
        fields = {key: value for key, value in record.items() if key not in shared}
        for side in ("source", "target"):
            path = fields.get(f"{side}_path")
            # Print the path of an ID once, unless several files declare that ID.
            if path in shown and len(locations[hop[side]]) == 1:
                del fields[f"{side}_path"]
            elif path:
                shown.add(path)
        click.echo(sentinel("HOP", ordinal, **fields))
        for part in hop.get("fragments", ()):
            if "rule_error" in part:
                click.echo(
                    sentinel(
                        "RULE_ERROR",
                        ordinal,
                        fragment=part["fragment"],
                        error=part["rule_error"],
                        count=part["count"],
                    )
                )
    if depth > 1:
        for path in data["paths"]:
            click.echo(sentinel("PATH", ",".join(numbers[key] for key in path)))
    click.echo(fields_line("SUMMARY", hops=len(data["hops"]), direction=direction, truncated=data["truncated"]))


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
    shared = _shared(routes)
    click.echo(sentinel("MATRIX", data["matrix"], seed=data["seed"], direction=data["direction"]))
    if shared:
        click.echo(fields_line("SHARED", **shared))
    for route in routes:
        click.echo(fields_line("ROUTE", **{key: value for key, value in route.items() if key not in shared}))
    click.echo(fields_line("SUMMARY", truncated=data["truncated"]))
    echo_page(COMMAND, data["total"], data["offset"], data["limit"], len(routes), args)


@graph_cmd.command(name="paths")
@batch_option(
    help="""Nonempty JSON array. Each request needs a seed. Example '[{"seed":"CAP-DOCS-document-lookup"}]'"""
)
@click.argument("seed", metavar="[ID]", required=False)
@click.option("--direction", default="out", show_default=True, help="out follows authored links, in finds citations")
@click.option("--depth", type=int, help=f"Maximum citation hops (1 to {MAX_HOPS}, default 1)")
@click.option("--matrix", help="List UX routes by element-action or step-element, without --depth")
@click.option("--offset", type=int, default=0, show_default=True, help="Paths or matrix routes to skip")
@NAMESPACE
@HISTORY
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def paths_cmd(
    batch: tuple[str, ...],
    seed: str | None,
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
    """Trace ID or CAP-X#slug or INV-x#slug. A rule filters the first hop only. Open a hop or route with graph detail HANDLE."""
    if batch:
        queries = requests(
            batch, {"seed": str, "direction": str, "depth": int, "history": bool}, PathRequest, required="seed"
        )
        results = GraphPathsBatchUseCase().execute(resolve_root(workspace_root), queries)
        emit(results, lambda position, data: _render_paths(queries[position - 1], data, workspace_root))
        return
    if seed is None:
        raise click.MissingParameter(ctx=click.get_current_context(), param_type="argument", param_hint="ID")
    root = resolve_root(workspace_root)
    query = PathRequest(seed, direction, depth, limit, offset, namespace, history, matrix)
    _run(
        lambda: GraphPathsUseCase().execute(root, query),
        output_format,
        lambda data: _render_paths(query, data, workspace_root),
    )


def _render_paths(query: PathRequest, data: dict[str, Any], workspace_root: str | None) -> None:
    seed, direction, depth, matrix = query.seed, query.direction, query.depth, query.matrix
    limit, offset, view = query.limit, query.offset, query.view
    command = ["graph", "paths", seed, "--direction", direction]
    if matrix is not None:
        _echo_matrix(data, _page_args([*command, "--matrix", matrix], limit, view, workspace_root))
        return
    if depth is not None:
        command.extend(["--depth", str(depth)])
    _echo_paths(data, direction, depth or 1)
    args = _page_args(command, limit, view, workspace_root)
    if "hidden" not in data:
        echo_page(COMMAND, data["total"], offset, limit, len(data["paths"]), args)
        return
    history = _page_args(command, limit, View(view.namespace, history=True), workspace_root)
    echo_browsing_page(data["total"], offset, limit, len(data["paths"]), data["hidden"], args, history)


def _citation(item: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    """The fields of one citation without empty ones and the occurrence key, which repeats the path and span."""
    return {
        prefix + key: value
        for key, value in item.items()
        if value is not None and key != "occurrence" and (key != "proposed" or value)
    }


def _echo_occurrence(item: dict[str, Any]) -> None:
    if "cells" not in item:
        click.echo(fields_line("OCCURRENCE", **_citation(item)))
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
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def detail_cmd(handle: str, offset: int, limit: int, workspace_root: str | None, output_format: str) -> None:
    """Page the evidence of a handle from graph paths or graph changes. The handle needs no other option."""
    root = resolve_root(workspace_root)

    def render(data: dict[str, Any]) -> None:
        if "matrix" in data:
            click.echo(sentinel("MATRIX", data["matrix"], seed=data["seed"], direction=data["direction"]))
        for item in data["occurrences"]:
            if "before" in item:
                _echo_change("OCCURRENCE", item)
            else:
                _echo_occurrence(item)
        args = _page_args(["graph", "detail", handle], limit, View(), workspace_root)
        click.echo(fields_line("SUMMARY", **_inputs(data), truncated=data["truncated"]))
        echo_page(COMMAND, data["total"], offset, limit, len(data["occurrences"]), args)

    _run(lambda: GraphDetailUseCase().execute(root, handle, offset, limit), output_format, render)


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


def _inputs(data: dict[str, Any]) -> dict[str, Any]:
    """The compared inputs, on a change report only."""
    return {key: data[key] for key in ("before_id", "after_id", "staged", "namespace", "history") if key in data}


def _echo_change(name: str, item: dict[str, Any]) -> None:
    fields = {}
    for key, value in item.items():
        if value is None:
            continue
        if key in ("before", "after"):
            fields.update(_citation(value, f"{key}_"))
        else:
            fields[key] = value
    click.echo(fields_line(name, **fields))


@graph_cmd.command(name="changes")
@click.option("--staged", is_flag=True, help="Compare HEAD to the commit index instead of the working tree")
@OFFSET
@NAMESPACE
@HISTORY
@LIMIT
@WORKSPACE
@FORMAT_OPTION
@boundary
def changes_cmd(
    staged: bool,
    offset: int,
    namespace: str | None,
    history: bool,
    limit: int,
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Review citation changes since HEAD. Open a change with graph detail HANDLE."""
    from devkit_docs.features.documents.usecases.graph_changes import GraphChangesUseCase

    root = resolve_root(workspace_root)
    view = View(namespace, history)

    def render(data: dict[str, Any]) -> None:
        for item in data["groups"]:
            _echo_change("CHANGE", item)
        click.echo(fields_line("SUMMARY", **_inputs(data), truncated=data["truncated"]))
        command = ["graph", "changes", *(["--staged"] if staged else [])]
        args = _page_args(command, limit, view, workspace_root)
        echo_page(COMMAND, data["total"], offset, limit, len(data["groups"]), args)

    _run(
        lambda: GraphChangesUseCase().execute(root, view, staged=staged, offset=offset, limit=limit),
        output_format,
        render,
    )
