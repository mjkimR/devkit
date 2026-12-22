"""Build one disposable GraphQLite database and isolate native execution in a child process."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from devkit.advisory import Actor, AdvisoryError, Retry

from devkit_docs.features.documents.models.content import Binding, Occurrence
from devkit_docs.features.documents.models.graph import (
    CONTENT_PROPERTIES,
    DOCUMENT_PROPERTIES,
    EDGE_PROPERTIES,
    MAX_BYTES,
    TIMEOUT_SECONDS,
    UNRESOLVED_PROPERTIES,
    Edge,
    Graph,
    Node,
    Query,
    Scalar,
    Unresolved,
)

type _Node = tuple[str, dict[str, Scalar], str]
type _Link = tuple[str, str, dict[str, Scalar], str]


def _engine_error(message: str, fix: str) -> AdvisoryError:
    return AdvisoryError(message, code="DOCS_GRAPH_ENGINE", actor=Actor.USER, retry=Retry.AFTER_FIX, fix=fix)


def _properties(record: Node | Unresolved | Edge | Binding, names: tuple[str, ...]) -> dict[str, Scalar]:
    return _scalars({name: getattr(record, name) for name in names})


def _scalars(values: dict[str, Scalar]) -> dict[str, Scalar]:
    # GraphQLite 1.0.0 reads text as C strings. A NUL would silently change equality and returned values.
    props: dict[str, Scalar] = {}
    for name, value in values.items():
        if isinstance(value, str) and "\0" in value:
            raise _engine_error(
                f"The graph engine cannot represent a NUL in {name}.",
                "Remove the embedded NUL from the indexed document and retry.",
            )
        if value is not None:
            props[name] = value
    return props


def _reasons(bindings: tuple[Binding, ...]) -> str | None:
    if not bindings:
        return "absent"
    if len(bindings) == 1:
        return bindings[0].reason
    failures = []
    for binding in bindings:
        if binding.reason:
            written = binding.written
            if binding.key:
                written += f" {binding.key}"
            if binding.fragment is not None:
                written += f"#{binding.fragment}"
            failures.append(f"{written}: {binding.reason}")
    return "; ".join(failures) or None


def _interaction(row: Occurrence) -> dict[str, Scalar]:
    return _scalars(
        {
            "source": row.source,
            "path": row.path,
            "line": row.line,
            "start": row.start,
            "end": row.end,
            "occurrence": row.occurrence,
            "trigger": row.trigger,
            "trigger_cell": row.cells[0],
            "step": row.cells[1],
            "from": row.cells[2],
            "to": row.cells[3],
            "target": row.cells[4],
            "capability": row.cells[5],
            "feedback": row.cells[6],
            "item_reason": row.item.reason,
            "step_reason": "global" if row.global_reason is not None else _reasons(row.steps),
            "global_reason": row.global_reason,
            "target_reason": row.target.reason,
            "capability_reason": _reasons(row.capabilities),
        }
    )


def _links(row: Occurrence) -> Iterator[tuple[str, str, Binding]]:
    yield "ON_ITEM", "ContentItem", row.item
    for step in row.steps:
        yield "SERVES", "Step", step
    yield "TARGETS", "Document", row.target
    for capability in row.capabilities:
        yield "USES_CAPABILITY", "Document", capability


def _content(rows: tuple[Occurrence, ...], documents: dict[str, str], nodes: list[_Node], edges: list[_Link]) -> None:
    # Share each step or item by physical owner and key, even when a row uses an alias.
    local: dict[tuple[str, str, str], str] = {}
    for row in rows:
        key = str(len(nodes))
        nodes.append((key, _interaction(row), "Interaction"))
        owner = documents[row.path]
        evidence: dict[str, Scalar] = {"occurrence": row.occurrence, "written": row.cells[0]}
        edges.append((owner, key, evidence, "HAS_INTERACTION"))
        for relation, label, binding in _links(row):
            if binding.reason is not None or binding.path is None:
                continue
            if label == "Document":
                target = documents[binding.path]
            else:
                if binding.key is None:
                    continue
                identity = (label, binding.path, binding.key)
                if identity not in local:
                    local[identity] = str(len(nodes))
                    nodes.append((local[identity], _properties(binding, CONTENT_PROPERTIES[label]), label))
                target = local[identity]
            props = _scalars({"occurrence": row.occurrence, "written": binding.written})
            if relation == "USES_CAPABILITY":
                props.update(_properties(binding, ("fragment", "rule_error")))
            edges.append((key, target, props, relation))


def _request(graph: Graph, query: Query, rows: tuple[Occurrence, ...]) -> bytes:
    # Bulk insertion uses the external key to wire endpoints. The Document properties
    # replace its default "id" with the canonical ID, which need not be unique.
    keys: dict[Node | Unresolved, str] = {node: str(i) for i, node in enumerate(graph.nodes)}
    edges: list[_Link] = []
    for edge in graph.edges:
        if isinstance(edge.target, Unresolved) and edge.target not in keys:
            keys[edge.target] = str(len(keys))
        props = _properties(edge, EDGE_PROPERTIES)
        edges.append((keys[edge.source], keys[edge.target], props, edge.relation))
    nodes: list[_Node] = []
    for node, key in keys.items():
        if isinstance(node, Node):
            nodes.append((key, _properties(node, DOCUMENT_PROPERTIES), "Document"))
        else:
            nodes.append((key, _properties(node, UNRESOLVED_PROPERTIES), "Unresolved"))
    if query.content and rows:
        _content(rows, {node.path: keys[node] for node in graph.nodes}, nodes, edges)
    return json.dumps((nodes, edges, query.statement, query.params, query.columns, query.limit)).encode()


def _read(path: Path, query: Query) -> dict[str, Any]:
    import graphqlite

    rows: list[dict[str, Any]] = []
    result = {"columns": list(query.columns), "rows": rows, "truncated": False}
    size = len(json.dumps(result, ensure_ascii=False).encode())
    with closing(sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)) as reader:
        graphqlite.load(reader)
        reader.execute("PRAGMA query_only=ON")
        cursor = reader.execute("SELECT row FROM cypher_rows(?, ?)", (query.statement, json.dumps(query.params)))
        for (record,) in cursor:
            if len(rows) == query.limit:
                result["truncated"] = True
                break
            values = json.loads(record)
            row = {name: values[name] for name in query.columns}
            size += len(json.dumps(row, ensure_ascii=False).encode()) + (2 if rows else 0)
            if size > MAX_BYTES:
                result["truncated"] = True
                break
            rows.append(row)
    return result


def _worker() -> None:
    if sqlite3.sqlite_version_info < (3, 45):
        raise SystemExit(2)
    import graphqlite

    nodes, edges, statement, params, columns, limit = json.load(sys.stdin.buffer)
    path = Path.cwd() / "graph.db"
    with graphqlite.Graph(path) as writer:
        # Bulk insert allocates a fresh relationship for every occurrence, even for
        # parallel edges of the same type. Upsert would collapse them.
        writer.insert_graph_bulk(nodes, edges)
    result = _read(path, Query(statement, params, tuple(columns), limit))
    (path.parent / "result.json").write_bytes(json.dumps(result, ensure_ascii=False).encode())


def _isolated(request: bytes) -> dict[str, Any]:
    # Keep the directory lifetime in the parent so cleanup also runs after a native hang or crash.
    command = [sys.executable, "-I", "-c", f"from {__name__} import _worker; _worker()"]
    with (
        TemporaryDirectory(prefix="devkit-graph-") as directory,
        subprocess.Popen(
            command, cwd=directory, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        ) as child,
    ):
        try:
            child.communicate(request, timeout=TIMEOUT_SECONDS)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
        if child.returncode:
            raise subprocess.CalledProcessError(child.returncode, command)
        return json.loads((Path(directory) / "result.json").read_bytes())


def execute(graph: Graph, query: Query, rows: tuple[Occurrence, ...] = ()) -> dict[str, Any]:
    """Execute a validated read. Deliver only a complete response from a successful worker."""
    try:
        return _isolated(_request(graph, query, rows))
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        reason = "was interrupted" if isinstance(exc, KeyboardInterrupt) else f"exceeded {TIMEOUT_SECONDS} seconds"
        raise AdvisoryError(
            f"Document graph query {reason}.",
            code="DOCS_GRAPH_TIMEOUT",
            actor=Actor.DEVELOPER,
            input_error=True,
            retry=Retry.AFTER_FIX,
            fix="Reduce the number of hops, select a narrower seed or use devkit docs graph paths ID.",
        ) from None
    except (OSError, subprocess.CalledProcessError, ValueError):
        raise _engine_error(
            "The document graph engine is unavailable or failed to execute the query.",
            "Install devkit-docs[graph] with SQLite 3.45+ and extension loading enabled. Check docs graph schema.",
        ) from None
