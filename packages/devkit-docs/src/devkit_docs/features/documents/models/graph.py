"""Engine-independent document graph records and the public Cypher vocabulary."""

from __future__ import annotations

import json
from dataclasses import dataclass, fields

from devkit_docs.features.documents.models.namespace import GLOBAL

MAX_HOPS = 3
MAX_BYTES = 65_536
DEFAULT_LIMIT = 50
MAX_LIMIT = 500
MAX_INPUT_BYTES = 8_192
TIMEOUT_SECONDS = 10

LABELS = ("Document", "Unresolved", "Interaction", "ContentItem", "Step")
RELATIONS = ("REFERENCES", "DEPENDS_ON", "SUPERSEDES")
ALL_RELATIONS = (
    *RELATIONS,
    "HAS_INTERACTION",
    "ON_ITEM",
    "SERVES",
    "TARGETS",
    "USES_CAPABILITY",
)
CONTENT_PROPERTIES = {
    "Interaction": (
        "source",
        "path",
        "line",
        "start",
        "end",
        "occurrence",
        "trigger",
        "trigger_cell",
        "step",
        "from",
        "to",
        "target",
        "capability",
        "feedback",
        "item_reason",
        "step_reason",
        "global_reason",
        "target_reason",
        "capability_reason",
    ),
    "ContentItem": ("id", "path", "key", "line", "text"),
    "Step": ("id", "path", "key", "line", "text"),
    "HAS_INTERACTION": ("occurrence", "written"),
    "ON_ITEM": ("occurrence", "written"),
    "SERVES": ("occurrence", "written"),
    "TARGETS": ("occurrence", "written"),
    "USES_CAPABILITY": ("occurrence", "written", "fragment", "rule_error"),
}


def encode(value: object) -> bytes:
    """The compact UTF-8 JSON of a result, for output budgets and evidence digests."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "backslashreplace")


@dataclass(frozen=True, slots=True)
class View:
    """Select current documents across all namespaces by default, after resolving references."""

    namespace: str | None = None
    history: bool = False

    def shows(self, node: Node) -> bool:
        return (self.history or not node.history) and (
            self.namespace is None or node.namespace in (self.namespace, GLOBAL)
        )


@dataclass(frozen=True, slots=True)
class Node:
    """A Document whose workspace-relative path distinguishes collisions on canonical ID."""

    id: str
    path: str
    status: str
    history: bool
    namespace: str


@dataclass(frozen=True, slots=True)
class Unresolved:
    """A document reference with no unique target in the full index."""

    written: str
    reason: str


@dataclass(frozen=True, slots=True)
class Edge:
    """One directed occurrence with its original spelling and position in the source.

    Line and column are one-based. The character span is half-open. A fragment failure
    preserves the resolved document and the written fragment. An entry failure
    contributes to the endpoint reason. Only a rule failure sets ``rule_error``.
    """

    source: Node
    target: Node | Unresolved
    relation: str
    occurrence: str
    field: str
    written: str
    line: int
    column: int
    start: int
    end: int
    source_rule: str | None = None
    fragment: str | None = None
    rule_error: str | None = None
    scope: str | None = None
    statement: str | None = None
    statement_line: int | None = None
    proposed: bool = False
    entry_error: str | None = None

    @property
    def endpoint(self) -> tuple[str, str | None, str | None]:
        """The canonical ID and path with any entry failure, or the spelling and document failure."""
        if isinstance(self.target, Node):
            return self.target.id, self.target.path, self.entry_error
        return self.target.written, None, self.target.reason


DOCUMENT_PROPERTIES = tuple(field.name for field in fields(Node))
UNRESOLVED_PROPERTIES = tuple(field.name for field in fields(Unresolved))
# Endpoint metadata belongs to the hop key, outside the public Cypher relationship properties.
EDGE_PROPERTIES = tuple(
    field.name for field in fields(Edge) if field.name not in {"source", "target", "relation", "entry_error"}
)


@dataclass(frozen=True, slots=True)
class Graph:
    """Selected documents and their occurrences. Unresolved nodes appear only as targets."""

    view: View
    nodes: tuple[Node, ...]
    edges: tuple[Edge, ...]

    def select(self, view: View) -> Graph:
        """Narrow the view. A hidden endpoint drops its edge and never becomes unresolved."""
        nodes = tuple(node for node in self.nodes if view.shows(node))
        paths = {node.path for node in nodes}
        edges = tuple(
            edge
            for edge in self.edges
            if edge.source.path in paths and (isinstance(edge.target, Unresolved) or edge.target.path in paths)
        )
        return Graph(view, nodes, edges)


type Scalar = str | int | float | bool | None


@dataclass(frozen=True, slots=True, init=False)
class Query:
    """A validated read with separate, immutable scalar bindings for the isolated reader."""

    statement: str
    _bindings: tuple[tuple[str, Scalar], ...]
    columns: tuple[str, ...]
    limit: int
    content: bool

    def __init__(
        self, statement: str, params: dict[str, Scalar], columns: tuple[str, ...], limit: int, *, content: bool = False
    ) -> None:
        object.__setattr__(self, "statement", statement)
        object.__setattr__(self, "_bindings", tuple(params.items()))
        object.__setattr__(self, "columns", columns)
        object.__setattr__(self, "limit", limit)
        object.__setattr__(self, "content", content)

    @property
    def params(self) -> dict[str, Scalar]:
        return dict(self._bindings)
