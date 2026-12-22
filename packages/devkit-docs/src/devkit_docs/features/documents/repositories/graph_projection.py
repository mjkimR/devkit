"""Resolve a captured set of documents and reuse unaffected HEAD occurrences."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path

from devkit_docs.features.documents.models.graph import Edge, Graph, Node, Unresolved, View
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.models.namespace import GLOBAL, Namespace
from devkit_docs.features.documents.repositories.config import captured_docs_config
from devkit_docs.features.documents.repositories.graph import project_edges
from devkit_docs.features.documents.repositories.index import DocumentIndex

type Resolver = Callable[[DocumentIndex, Sequence[Namespace]], Callable[[Document], str]]
type Validate = Callable[[Sequence[Namespace], str], str]

_FULL = View(history=True)


class Projection:
    """Keep the full index and all derived nodes independent of the requested view."""

    def __init__(
        self, root: Path, files: dict[str, str], config: str | None, namespace_resolver: Resolver, require: Validate
    ) -> None:
        self._require = require
        root = root.resolve()
        self._files = files.copy()
        self._config = config
        self._namespaces = captured_docs_config(config).namespaces
        self.index = DocumentIndex.load(
            root,
            # The capture preserves walk order for diagnostics and duplicate declarations.
            files=(root / path for path in self._files),
            read=lambda path: self._files[path.relative_to(root).as_posix()],
        )
        namespace_of = namespace_resolver(self.index, self._namespaces)
        self._nodes = {
            doc.path: Node(doc.id, doc.path, doc.status, self.index.is_browsing_historical(doc), namespace_of(doc))
            for doc in self.index.documents
        }
        self.nodes = tuple(self._nodes.values())

    def full(self) -> Graph:
        return project_edges(self.index, _FULL, self._nodes, files=self._files)

    def _scope(self) -> dict[str, tuple[bool, str]]:
        """Track even unchanged bundle members whose anchor changes their visibility."""
        return {
            node.path: (node.history, node.namespace) for node in self.nodes if node.history or node.namespace != GLOBAL
        }

    def incremental(self, previous: Projection, baseline: Graph) -> Graph:
        """Reuse only whole sources of a validated, unfiltered projection of previous."""
        if baseline.view != _FULL or baseline.nodes != previous.nodes:
            return self.full()
        if self._config != previous._config or self._scope() != previous._scope():
            return self.full()

        changed = {
            path
            for path in self._files.keys() | previous._files.keys()
            if self._files.get(path) != previous._files.get(path) or self._nodes.get(path) != previous._nodes.get(path)
        }
        if not changed:
            return baseline

        # Include both sets of spellings even for rule edits which leave the node identical.
        names = {
            name
            for index in (previous.index, self.index)
            for doc in index.documents
            if doc.path in changed
            for name in (doc.id, *doc.aliases)
        }
        # A third spelling in a statement or superseded_by can change replacement evidence.
        affected = changed | {
            edge.source.path for edge in baseline.edges if edge.written in names or edge.relation == "SUPERSEDES"
        }
        reuse: dict[str, list[Edge]] = {path: [] for path in self._nodes if path not in affected}
        for edge in baseline.edges:
            if edge.source.path in reuse:
                reuse[edge.source.path].append(edge)
        return project_edges(self.index, _FULL, self._nodes, files=self._files, reuse=reuse)

    def select(self, graph: Graph, view: View) -> Graph:
        """Resolve first, then omit hidden endpoints without inventing broken links."""
        if view.namespace is not None:
            self._require(self._namespaces, view.namespace)
        nodes = tuple(
            node
            for node in graph.nodes
            if (view.namespace is None or node.namespace in (view.namespace, GLOBAL))
            and (view.history or not node.history)
        )
        visible = {node.path for node in nodes}
        edges = tuple(
            edge
            for edge in graph.edges
            if edge.source.path in visible and (isinstance(edge.target, Unresolved) or edge.target.path in visible)
        )
        return Graph(view, nodes, edges)
