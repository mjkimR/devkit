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
    DEFAULT_LIMIT,
    DOCUMENT_PROPERTIES,
    EDGE_PROPERTIES,
    LABELS,
    MAX_BYTES,
    MAX_HOPS,
    MAX_INPUT_BYTES,
    MAX_LIMIT,
    RELATIONS,
    TIMEOUT_SECONDS,
    UNRESOLVED_PROPERTIES,
    Graph,
    Node,
    View,
)
from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.documents.repositories.graph import read_index

type GraphResult = tuple[dict[str, Any], Sequence[AdvisoryError]]


class GraphSchemaUseCase(BaseUseCase):
    """Describe the supported view and Cypher subset without opening a workspace or engine."""

    def execute(self) -> dict[str, Any]:
        from devkit_docs.features.documents.services.cypher import GRAMMAR

        return {
            "labels": LABELS,
            "relationships": RELATIONS,
            "properties": {
                "Document": DOCUMENT_PROPERTIES,
                "Unresolved": UNRESOLVED_PROPERTIES,
                "relationships": EDGE_PROPERTIES,
            },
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
            ],
        }


def project(index: DocumentIndex, view: View) -> Graph:
    """Resolve against the full index. A hidden target drops its edge and never becomes unresolved."""
    from devkit_docs.features.documents.repositories.config import read_docs_config
    from devkit_docs.features.documents.repositories.graph import project_edges
    from devkit_docs.features.documents.services.namespaces import namespace_resolver, select

    namespaces = read_docs_config(index.root).namespaces
    selection = select(namespaces, index.root, index.root, view.namespace, every=view.namespace is None)
    namespace_of = namespace_resolver(index, namespaces)
    nodes: dict[str, Node] = {}
    for doc in index.documents:
        namespace = namespace_of(doc)
        history = index.is_browsing_historical(doc)
        if selection.matches(namespace) and (view.history or not history):
            nodes[doc.path] = Node(doc.id, doc.path, doc.status, history, namespace)
    return project_edges(index, view, nodes)


def _check_limit(limit: int) -> None:
    if not 1 <= limit <= MAX_LIMIT:
        raise ArgumentError(
            f"--limit {limit} is out of range",
            target_files=["--limit"],
            fix=f"Pass --limit between 1 and {MAX_LIMIT}",
        )


class GraphPathsUseCase(BaseUseCase):
    """Resolve the seed against the whole index before tracing the selected projection."""

    def execute(self, root: Path, view: View, seed: str, direction: str, depth: int, limit: int) -> GraphResult:
        from devkit_docs.features.documents.services.graph import paths

        _check_limit(limit)
        if direction not in ("out", "in") or not 1 <= depth <= MAX_HOPS:
            raise ArgumentError(
                "Invalid graph direction or depth",
                target_files=["--direction", "--depth"],
                fix=f"Pass --direction out or in and --depth between 1 and {MAX_HOPS}",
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

        _check_limit(limit)
        if offset < 0:
            raise ArgumentError(
                f"--offset {offset} is negative", target_files=["--offset"], fix="Pass --offset 0 or more"
            )
        index = read_index(root)
        with index.problems_on_refusal():
            return detail(project(index, view), handle, offset, limit), index.problems


class GraphQueryUseCase(BaseUseCase):
    """Validate the statement and bindings before projecting documents or opening the reader."""

    def execute(self, root: Path, view: View, statement: str, params: str, limit: int) -> GraphResult:
        from devkit_docs.features.documents.repositories.cypher import execute
        from devkit_docs.features.documents.services.cypher import parse

        query = parse(statement, params, limit)
        index = read_index(root)
        with index.problems_on_refusal():
            return execute(project(index, view), query), index.problems
