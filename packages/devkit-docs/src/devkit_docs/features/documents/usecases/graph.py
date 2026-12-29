"""Discover the document graph, trace citations and run a bounded read-only query."""

from __future__ import annotations

import shlex
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.invocation import devkit_command

from devkit_docs.base.layout import anchor_of
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.models.graph import (
    ALL_RELATIONS,
    CONTENT_PROPERTIES,
    DEFAULT_LIMIT,
    DOCUMENT_PROPERTIES,
    EDGE_PROPERTIES,
    LABELS,
    MAX_BYTES,
    MAX_HOPS,
    MAX_INPUT_BYTES,
    MAX_LIMIT,
    TIMEOUT_SECONDS,
    UNRESOLVED_PROPERTIES,
    Graph,
    Node,
    View,
)
from devkit_docs.features.documents.models.ids import Kind, split_citation
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.repositories.graph import read_index

type GraphResult = tuple[dict[str, Any], Sequence[AdvisoryError]]

MATRICES = ("element-action", "step-element")


class GraphSchemaUseCase(BaseUseCase):
    """Describe the supported view and Cypher subset without opening a workspace or engine."""

    def execute(self) -> dict[str, Any]:
        from devkit_docs.features.documents.services.cypher import GRAMMAR

        return {
            "labels": LABELS,
            "relationships": ALL_RELATIONS,
            "properties": {
                "Document": DOCUMENT_PROPERTIES,
                "Unresolved": UNRESOLVED_PROPERTIES,
                "relationships": EDGE_PROPERTIES,
                **CONTENT_PROPERTIES,
            },
            "matrices": MATRICES,
            "filters": {
                "namespace": "All namespaces by default. --namespace NAME includes global documents.",
                "history": "Current documents by default. --history includes historical documents.",
            },
            "directions": {
                "out": "Default. Follow authored links from the seed or within its rule.",
                "in": "Follow citations to the seed or its exact rule. Later hops join by document.",
            },
            "grammar": GRAMMAR,
            "limits": {
                "default_depth": 1,
                "max_hops": MAX_HOPS,
                "default_limit": DEFAULT_LIMIT,
                "max_limit": MAX_LIMIT,
                "max_statement_bytes": MAX_INPUT_BYTES,
                "max_params_bytes": MAX_INPUT_BYTES,
                "max_result_bytes": MAX_BYTES,
                "timeout_seconds": TIMEOUT_SECONDS,
            },
            "examples": [
                {
                    "statement": (
                        "MATCH (d:Document)-[r:REFERENCES]->(:Document {id: $id}) "
                        "WHERE r.fragment = $rule OPTIONAL MATCH (other:Document)-[:REFERENCES]->(d) "
                        "RETURN DISTINCT d.id AS direct, other.id AS indirect ORDER BY direct, indirect LIMIT 50"
                    ),
                    "params": {"id": "CAP-DOCS-document-model", "rule": "outcome-traces"},
                },
                {
                    "statement": (
                        "MATCH (:Document {id: $id})<-[:REFERENCES*1..2]-(d:Document) "
                        "RETURN DISTINCT d.id AS source ORDER BY source LIMIT 50"
                    ),
                    "params": {"id": "ADR-document-graph-comparisons"},
                },
                {
                    "statement": (
                        "MATCH (i:Interaction)-[:TARGETS]->(:Document {id: $id}) "
                        "RETURN i.source AS element, i.trigger AS action, i.occurrence AS row_id "
                        "ORDER BY element, row_id LIMIT 50"
                    ),
                    "params": {"id": "UX-read-supporting-artifact"},
                },
            ],
        }


def project(
    index: DocumentIndex,
    view: View,
    *,
    files: dict[str, str] | None = None,
    namespaces: Sequence[Namespace] | None = None,
) -> Graph:
    """Resolve against the full index. A hidden target drops its edge and never becomes unresolved.

    A captured side passes its own ``files`` and ``namespaces``. Otherwise both come from the workspace.
    """
    from devkit_docs.features.documents.repositories.graph import project_edges

    nodes = {node.path: node for node in _nodes(index, view, index.documents, namespaces) if view.shows(node)}
    return project_edges(index, view, nodes, files=files)


def _nodes(
    index: DocumentIndex, view: View, documents: Iterable[Document], namespaces: Sequence[Namespace] | None = None
) -> Iterator[Node]:
    """Describe documents whether or not the view shows them. The view's namespace must be registered."""
    from devkit_docs.features.documents.repositories.config import read_docs_config
    from devkit_docs.features.documents.services.namespaces import namespace_resolver, require

    if namespaces is None:
        namespaces = read_docs_config(index.root).namespaces
    if view.namespace is not None:
        require(namespaces, view.namespace)
    namespace_of = namespace_resolver(index, namespaces)
    for doc in documents:
        yield Node(doc.id, doc.path, doc.status, index.is_browsing_historical(doc), namespace_of(doc))


def _check_seed(
    index: DocumentIndex,
    view: View,
    document: Document,
    command: list[str],
    *,
    namespaces: Sequence[Namespace] | None = None,
) -> None:
    """Name each filter that omits the seed. ``command`` is the request without its view options."""
    (node,) = _nodes(index, view, [document], namespaces)
    if view.shows(node):
        return
    reasons = []
    shown = View(view.namespace, view.history or node.history)
    if shown != view:
        origin = f"status {node.status}"
        if not node.status:
            anchor = anchor_of(node.path)
            returned = any(item.path == anchor and item.status == "returned" for item in index.documents)
            origin = "part of a returned bundle" if returned else "part of a completed bundle"
        reasons.append(f"it is historical ({origin}) and --history is off")
    if not shown.shows(node):
        reasons.append(f"it belongs to namespace {node.namespace}, not --namespace {view.namespace}")
        shown = View(None, shown.history)
    args = [*command]
    if shown.namespace is not None:
        args.extend(["--namespace", shown.namespace])
    if shown.history:
        args.append("--history")
    if index.root != Path.cwd():
        args.extend(["-w", str(index.root)])
    raise ArgumentError(
        f"The selected graph omits {node.id}: {' and '.join(reasons)}.",
        target_files=[node.path],
        fix=f"Run `{devkit_command(f'docs graph {shlex.join(args)}')}`",
    )


def capture_index(root: Path, *, namespace_names: set[str] | None = None) -> tuple[DocumentIndex, dict[str, str]]:
    """Keep the index's exact inputs for interaction and citation projection in this read."""
    root = root.resolve()
    files: dict[str, str] = {}

    def read(path: Path) -> str:
        text = path.read_text(encoding="utf-8")
        files[path.relative_to(root).as_posix()] = text
        return text

    return DocumentIndex.load(root, read=read, namespace_names=namespace_names), files


def _check_limit(limit: int) -> None:
    if not 1 <= limit <= MAX_LIMIT:
        raise ArgumentError(
            f"--limit {limit} is out of range",
            target_files=["--limit"],
            fix=f"Pass --limit between 1 and {MAX_LIMIT}",
        )


def check_page(limit: int, offset: int) -> None:
    _check_limit(limit)
    if offset < 0:
        raise ArgumentError(f"--offset {offset} is negative", target_files=["--offset"], fix="Pass --offset 0 or more")


def _matrix_paths(root: Path, view: View, seed: str, direction: str, name: str, offset: int, limit: int) -> GraphResult:
    from devkit_docs.features.documents.services.content import interactions
    from devkit_docs.features.documents.services.matrix import matrix

    index, files = capture_index(root)
    with index.problems_on_refusal():
        document = index.resolve((split_citation(seed) or (seed, None))[0])
        if document.kind is not Kind.UX:
            raise ArgumentError("A matrix requires a UX seed.", target_files=[seed], fix="Choose a UX document ID.")
        _check_seed(index, view, document, ["paths", seed, "--direction", direction, "--matrix", name])
        rows = interactions(index, project(index, view, files=files), files)
        return matrix(rows, document.id, document.path, direction, name, offset, limit), index.problems


@dataclass(frozen=True)
class PathRequest:
    seed: str
    direction: str = "out"
    depth: int | None = None
    limit: int = DEFAULT_LIMIT
    offset: int = 0
    namespace: str | None = None
    history: bool = False
    matrix: str | None = None

    @property
    def view(self) -> View:
        return View(self.namespace, self.history)

    def __post_init__(self) -> None:
        direction, depth, matrix = self.direction, self.depth, self.matrix
        check_page(self.limit, self.offset)
        if matrix is not None and (matrix not in MATRICES or depth is not None):
            raise ArgumentError(
                "Invalid matrix or explicit depth for a matrix.",
                target_files=["--matrix", "--depth"],
                fix="Pass --matrix element-action or --matrix step-element without --depth.",
            )
        depth = 1 if depth is None else depth
        if direction not in ("out", "in") or not 1 <= depth <= MAX_HOPS:
            raise ArgumentError(
                "Invalid graph direction or depth",
                target_files=["--direction", "--depth"],
                fix=f"Pass --direction out or in and --depth between 1 and {MAX_HOPS}",
            )


class GraphPathsUseCase(BaseUseCase):
    """Resolve the seed against the whole index before tracing the selected projection."""

    def execute(self, root: Path, request: PathRequest) -> GraphResult:
        if request.matrix is not None:
            return _matrix_paths(
                root, request.view, request.seed, request.direction, request.matrix, request.offset, request.limit
            )
        return _trace(read_index(root), request)


class GraphPathsBatchUseCase(BaseUseCase):
    """Capture one read-only index and resolve each ordinary traversal independently."""

    def execute(self, root: Path, requests: list[PathRequest]) -> list[GraphResult | AdvisoryError]:
        from devkit_docs.features.documents.repositories.config import read_docs_config

        namespaces = read_docs_config(root).namespaces
        index, files = capture_index(root, namespace_names={entry.name for entry in namespaces})
        results: list[GraphResult | AdvisoryError] = []
        for request in requests:
            try:
                results.append(_trace(index, request, files=files, namespaces=namespaces))
            except AdvisoryError as exc:
                results.append(exc)
        return results


def _trace(
    index: DocumentIndex,
    request: PathRequest,
    *,
    files: dict[str, str] | None = None,
    namespaces: Sequence[Namespace] | None = None,
) -> GraphResult:
    from devkit_docs.features.documents.services.graph import partners, paths

    seed, direction, depth = request.seed, request.direction, request.depth or 1
    view, offset, limit = request.view, request.offset, request.limit
    with index.problems_on_refusal():
        if split_citation(seed) is None:
            document = index.resolve(seed)
            canonical = document.id
        else:
            document, rule, _ = index.lookup_rule(seed)
            canonical = index.rule_id(document, rule)
        hops = ["--depth", str(depth)] if depth > 1 else []
        _check_seed(index, view, document, ["paths", seed, "--direction", direction, *hops], namespaces=namespaces)
        if depth > 1:
            graph = project(index, view, files=files, namespaces=namespaces)
            data = paths(graph, canonical, direction, depth, offset, limit, seed_path=document.path)
            return data, index.problems
        # One projection serves the page and the count of the partners that --history adds.
        full = project(index, View(view.namespace, history=True), files=files, namespaces=namespaces)
        graph = full.select(view)
        data = paths(graph, canonical, direction, depth, offset, limit, seed_path=document.path)
        every, shown = (partners(g, canonical, direction, seed_path=document.path) for g in (full, graph))
        return {**data, "hidden": len(every - shown)}, index.problems


class GraphQueryUseCase(BaseUseCase):
    """Validate the statement and bindings before projecting documents or opening the reader."""

    def execute(self, root: Path, view: View, statement: str, params: str, limit: int) -> GraphResult:
        from devkit_docs.features.documents.repositories.cypher import execute
        from devkit_docs.features.documents.services.cypher import parse

        query = parse(statement, params, limit)
        if query.content:
            from devkit_docs.features.documents.services.content import interactions

            index, files = capture_index(root)
            with index.problems_on_refusal():
                graph = project(index, view, files=files)
                return execute(graph, query, interactions(index, graph, files)), index.problems
        index = read_index(root)
        with index.problems_on_refusal():
            return execute(project(index, view), query), index.problems
