"""Discover the document graph, trace citations and run a bounded read-only query."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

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
                    "params": {"id": "ADR-document-graph-projection"},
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
    from devkit_docs.features.documents.repositories.config import read_docs_config
    from devkit_docs.features.documents.repositories.graph import project_edges
    from devkit_docs.features.documents.services.namespaces import namespace_resolver, require

    if namespaces is None:
        namespaces = read_docs_config(index.root).namespaces
    if view.namespace is not None:
        require(namespaces, view.namespace)
    namespace_of = namespace_resolver(index, namespaces)
    nodes = {
        doc.path: Node(doc.id, doc.path, doc.status, index.is_browsing_historical(doc), namespace_of(doc))
        for doc in index.documents
    }
    return project_edges(index, view, {path: node for path, node in nodes.items() if view.shows(node)}, files=files)


def _capture(root: Path) -> tuple[DocumentIndex, dict[str, str]]:
    """Keep the index's exact inputs for interaction and citation projection in this read."""
    root = root.resolve()
    files: dict[str, str] = {}

    def read(path: Path) -> str:
        text = path.read_text(encoding="utf-8")
        files[path.relative_to(root).as_posix()] = text
        return text

    return DocumentIndex.load(root, read=read), files


def _check_limit(limit: int) -> None:
    if not 1 <= limit <= MAX_LIMIT:
        raise ArgumentError(
            f"--limit {limit} is out of range",
            target_files=["--limit"],
            fix=f"Pass --limit between 1 and {MAX_LIMIT}",
        )


def _check_page(limit: int, offset: int) -> None:
    _check_limit(limit)
    if offset < 0:
        raise ArgumentError(f"--offset {offset} is negative", target_files=["--offset"], fix="Pass --offset 0 or more")


def _matrix_paths(root: Path, view: View, seed: str, direction: str, name: str, offset: int, limit: int) -> GraphResult:
    from devkit_docs.features.documents.services.content import interactions
    from devkit_docs.features.documents.services.matrix import matrix

    index, files = _capture(root)
    with index.problems_on_refusal():
        document = index.resolve((split_citation(seed) or (seed, None))[0])
        graph = project(index, view, files=files)
        if document.kind is not Kind.UX or not any(node.path == document.path for node in graph.nodes):
            raise ArgumentError(
                "A matrix requires a UX seed in the selected graph.",
                target_files=[seed],
                fix="Choose a UX document ID, remove --namespace or include --history.",
            )
        rows = interactions(index, graph, files)
        return matrix(view, rows, document.id, document.path, direction, name, offset, limit), index.problems


class GraphPathsUseCase(BaseUseCase):
    """Resolve the seed against the whole index before tracing the selected projection."""

    def execute(
        self,
        root: Path,
        view: View,
        seed: str,
        direction: str,
        depth: int | None,
        limit: int,
        *,
        matrix: str | None = None,
        offset: int = 0,
    ) -> GraphResult:
        from devkit_docs.features.documents.services.graph import paths

        _check_page(limit, offset)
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
        if matrix is not None:
            return _matrix_paths(root, view, seed, direction, matrix, offset, limit)
        if offset:
            raise ArgumentError(
                "Only matrix routes can be paged.", target_files=["--offset"], fix="Remove --offset or pass --matrix."
            )
        index = read_index(root)
        with index.problems_on_refusal():
            if split_citation(seed) is None:
                document = index.resolve(seed)
                canonical = document.id
            else:
                document, rule, _ = index.lookup_rule(seed)
                canonical = index.rule_id(document, rule)
            return paths(
                project(index, view), canonical, direction, depth, limit, seed_path=document.path
            ), index.problems


class GraphDetailUseCase(BaseUseCase):
    """Check a handle against the rebuilt graph and page its occurrences."""

    def execute(self, root: Path, view: View, handle: str, offset: int, limit: int) -> GraphResult:
        from devkit_docs.features.documents.services.graph import detail

        _check_page(limit, offset)
        if handle.startswith("m-"):
            from devkit_docs.features.documents.services.content import interactions
            from devkit_docs.features.documents.services.matrix import detail as matrix_detail

            index, files = _capture(root)
            with index.problems_on_refusal():
                rows = interactions(index, project(index, view, files=files), files)
                return matrix_detail(view, rows, handle, offset, limit), index.problems
        index = read_index(root)
        with index.problems_on_refusal():
            return detail(project(index, view), handle, offset, limit), index.problems


class GraphQueryUseCase(BaseUseCase):
    """Validate the statement and bindings before projecting documents or opening the reader."""

    def execute(self, root: Path, view: View, statement: str, params: str, limit: int) -> GraphResult:
        from devkit_docs.features.documents.repositories.cypher import execute
        from devkit_docs.features.documents.services.cypher import parse

        query = parse(statement, params, limit)
        if query.content:
            from devkit_docs.features.documents.services.content import interactions

            index, files = _capture(root)
            with index.problems_on_refusal():
                graph = project(index, view, files=files)
                return execute(graph, query, interactions(index, graph, files)), index.problems
        index = read_index(root)
        with index.problems_on_refusal():
            return execute(project(index, view), query), index.problems
