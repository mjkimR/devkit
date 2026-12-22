"""Engine-independent document graph records and the public Cypher vocabulary."""

from __future__ import annotations

from dataclasses import dataclass, fields

MAX_HOPS = 3
MAX_BYTES = 65_536
DEFAULT_LIMIT = 50
MAX_LIMIT = 500
MAX_INPUT_BYTES = 8_192
TIMEOUT_SECONDS = 10

LABELS = ("Document", "Unresolved")
RELATIONS = ("REFERENCES", "DEPENDS_ON", "SUPERSEDES")


@dataclass(frozen=True, slots=True)
class View:
    """Select current documents across all namespaces by default, after resolving references."""

    namespace: str | None = None
    history: bool = False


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

    def __init__(self, statement: str, params: dict[str, Scalar], columns: tuple[str, ...], limit: int) -> None:
        object.__setattr__(self, "statement", statement)
        object.__setattr__(self, "_bindings", tuple(params.items()))
        object.__setattr__(self, "columns", columns)
        object.__setattr__(self, "limit", limit)

    @property
    def params(self) -> dict[str, Scalar]:
        return dict(self._bindings)
