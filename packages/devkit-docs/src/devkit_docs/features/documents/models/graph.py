"""Engine-independent document graph records and the public Cypher vocabulary."""

from __future__ import annotations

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

    Line and column are one-based. The character span is half-open. A rule error preserves
    the resolved document endpoint and the fragment as written.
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


DOCUMENT_PROPERTIES = tuple(field.name for field in fields(Node))
UNRESOLVED_PROPERTIES = tuple(field.name for field in fields(Unresolved))
EDGE_PROPERTIES = tuple(field.name for field in fields(Edge) if field.name not in {"source", "target", "relation"})


@dataclass(frozen=True, slots=True)
class Graph:
    """Selected documents and their occurrences. Unresolved nodes appear only as targets."""

    view: View
    nodes: tuple[Node, ...]
    edges: tuple[Edge, ...]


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
