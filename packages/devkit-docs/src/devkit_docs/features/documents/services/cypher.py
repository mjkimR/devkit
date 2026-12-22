"""Validate a complete read-only Cypher statement before opening the optional engine."""

from __future__ import annotations

import json
import math
import re
from collections import deque

from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import (
    ALL_RELATIONS,
    CONTENT_PROPERTIES,
    DOCUMENT_PROPERTIES,
    EDGE_PROPERTIES,
    LABELS,
    MAX_HOPS,
    MAX_INPUT_BYTES,
    MAX_LIMIT,
    RELATIONS,
    UNRESOLVED_PROPERTIES,
    Query,
    Scalar,
)

GRAMMAR = (
    "MATCH pattern [WHERE predicate] [OPTIONAL MATCH pattern [WHERE predicate]]... "
    "RETURN [DISTINCT] variable.property AS alias [, ...] "
    "[ORDER BY alias [ASC|DESC] [, ...]] [LIMIT positive_integer]. "
    "A pattern starts with (name:Label) or (:Label), optionally with {property: $param, ...} inside. "
    "Reuse a node with (name). Chain nodes with -[name:TYPE]-> or <-[name:TYPE]-, omitting the name "
    f"for anonymous or bounded edges such as -[:TYPE*1..{MAX_HOPS}]->. "
    f"Sum all maximum lengths across clauses up to {MAX_HOPS}. "
    "Each OPTIONAL MATCH must include an edge and reuse a previously bound node. "
    "A predicate is variable.property = $param [AND ...]. Bind every parameter with a JSON scalar without NUL."
)

# The final alternative captures every other non-space character, including unsupported syntax.
_TOKEN = re.compile(r"\$?[A-Za-z_][A-Za-z_0-9]*|[0-9]+|<-|->|\.\.|[^ \t\r\n]")
_NAME = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
_PROPERTIES = {
    "Document": DOCUMENT_PROPERTIES,
    "Unresolved": UNRESOLVED_PROPERTIES,
    **dict.fromkeys(RELATIONS, EDGE_PROPERTIES),
    **CONTENT_PROPERTIES,
}
_RESERVED = frozenset(
    [
        "MATCH",
        "OPTIONAL",
        "WHERE",
        "AND",
        "OR",
        "RETURN",
        "DISTINCT",
        "AS",
        "ORDER",
        "BY",
        "ASC",
        "DESC",
        "LIMIT",
        "SKIP",
        "WITH",
        "UNION",
        "UNWIND",
        "CREATE",
        "DELETE",
        "DETACH",
        "MERGE",
        "SET",
        "REMOVE",
        "CALL",
        "YIELD",
        "LOAD",
        "CSV",
        "DROP",
        "ALTER",
        "FOREACH",
        "TRUE",
        "FALSE",
        "NULL",
    ]
)


def _invalid(reason: str) -> ArgumentError:
    return ArgumentError(reason, fix="Run devkit docs graph schema for supported Cypher, parameters and limits.")


def _bindings(pairs: list[tuple[str, Scalar]]) -> dict[str, Scalar]:
    result: dict[str, Scalar] = {}
    for name, value in pairs:
        if name in result or not _NAME.fullmatch(name):
            raise _invalid("--params requires unique parameter names without the $ prefix")
        if isinstance(value, (dict, list)) or (isinstance(value, float) and not math.isfinite(value)):
            raise _invalid("--params values must be finite JSON scalars")
        if isinstance(value, str):
            if "\x00" in value:
                raise _invalid("The graph engine truncates strings at NUL. Remove NUL from --params values.")
            value.encode("utf-8")  # Escaped unpaired surrogates cannot be sent to the engine.
        result[name] = value
    return result


def parse(statement: str, params: str, limit: int) -> Query:
    """Keep parameter values separate and fetch at most one row beyond the CLI limit."""
    if not 1 <= limit <= MAX_LIMIT:
        raise _invalid(f"--limit must be between 1 and {MAX_LIMIT}")
    try:
        for name, text in (("statement", statement), ("--params", params)):
            if len(text.encode("utf-8")) > MAX_INPUT_BYTES:
                raise _invalid(f"{name} exceeds {MAX_INPUT_BYTES} UTF-8 bytes")
        bindings = json.loads(params, object_pairs_hook=_bindings)
    except (ValueError, RecursionError) as exc:
        raise _invalid("Expected UTF-8 Cypher and a JSON object for --params") from exc
    if not isinstance(bindings, dict):
        raise _invalid("--params must be a JSON object")

    parser = _Parser(statement)
    columns = parser.read()
    if parser.parameters != bindings.keys():
        raise _invalid("--params must supply exactly the parameters used in the statement")
    fetch = limit + 1
    if parser.tokens:
        statement = statement[: parser.tokens[0].start()]
        parser.expect("LIMIT")
        fetch = min(fetch, parser.positive())
        if parser.tokens:
            raise _invalid("Unexpected syntax after LIMIT")
    else:
        statement = statement.rstrip() + " "
    return Query(f"{statement}LIMIT {fetch}", bindings, columns, limit, content=parser.content)


class _Parser:
    def __init__(self, statement: str) -> None:
        self.tokens = deque(_TOKEN.finditer(statement))
        self.variables: dict[str, str] = {}
        self.parameters: set[str] = set()
        self.hops = 0
        self.content = False

    def take(self) -> str:
        if not self.tokens:
            raise _invalid("Incomplete Cypher statement")
        return self.tokens.popleft().group()

    def accept(self, token: str) -> bool:
        if self.tokens and self.tokens[0].group().upper() == token:
            self.tokens.popleft()
            return True
        return False

    def expect(self, token: str) -> None:
        if not self.accept(token):
            raise _invalid(f"Expected {token} in Cypher statement")

    def positive(self) -> int:
        token = self.take()
        if not re.fullmatch("[1-9][0-9]*", token):
            raise _invalid("Expected a positive integer literal")
        # No larger integer can affect a legal result. Avoid unbounded decimal conversion.
        return MAX_LIMIT + 1 if len(token) > len(str(MAX_LIMIT)) else int(token)

    def _name(self) -> str:
        name = self.take()
        if not _NAME.fullmatch(name) or name.upper() in _RESERVED:
            raise _invalid("Expected a Cypher identifier")
        return name

    def _parameter(self) -> None:
        token = self.take()
        if not token.startswith("$") or not _NAME.fullmatch(token[1:]):
            raise _invalid("Expected a named $parameter")
        self.parameters.add(token[1:])

    def _property(self) -> None:
        variable = self._name()
        self.expect(".")
        if variable not in self.variables or self.take() not in _PROPERTIES[self.variables[variable]]:
            raise _invalid("Unknown graph variable or property")

    def _node(self) -> str:
        self.expect("(")
        name = ""
        if not self.accept(":"):
            name = self._name()
            if self.accept(")"):
                if self.variables.get(name) not in LABELS:
                    raise _invalid("Expected a previously bound node or an explicit label")
                return name
            self.expect(":")
        label = self.take()
        if label not in LABELS:
            raise _invalid("Unknown node label")
        self.content |= label in CONTENT_PROPERTIES
        if name and self.variables.setdefault(name, label) != label:
            raise _invalid("Conflicting graph variable types")
        if self.accept("{"):
            seen: set[str] = set()
            while True:
                key = self.take()
                if key not in _PROPERTIES[label] or key in seen:
                    raise _invalid("Unknown or duplicate node property")
                seen.add(key)
                self.expect(":")
                self._parameter()
                if not self.accept(","):
                    break
            self.expect("}")
        self.expect(")")
        return name

    def _edge(self, incoming: bool) -> None:
        self.expect("[")
        name = ""
        if not self.accept(":"):
            name = self._name()
            self.expect(":")
            if name in self.variables:
                raise _invalid("Expected a new edge variable")
        relation = self.take()
        if relation not in ALL_RELATIONS:
            raise _invalid("Unknown relationship type")
        self.content |= relation in CONTENT_PROPERTIES
        if name:
            self.variables[name] = relation
        length = 1
        if self.accept("*"):
            if name:
                raise _invalid("A variable-length edge must be anonymous")
            minimum = self.positive()
            self.expect("..")
            length = self.positive()
            if minimum > length:
                raise _invalid("Reversed relationship bounds")
        self.hops += length
        if self.hops > MAX_HOPS:
            raise _invalid(f"Combined patterns exceed {MAX_HOPS} hops")
        self.expect("]")
        self.expect("-" if incoming else "->")

    def _match(self, *, optional: bool) -> None:
        self.expect("MATCH")
        previous = set(self.variables)
        start = self.hops
        nodes = {self._node()}
        while (incoming := self.accept("<-")) or self.accept("-"):
            self._edge(incoming)
            nodes.add(self._node())
        if optional and (self.hops == start or not nodes.intersection(previous)):
            raise _invalid("OPTIONAL MATCH must include an edge and reuse a previously bound node")
        if self.accept("WHERE"):
            while True:
                self._property()
                self.expect("=")
                self._parameter()
                if not self.accept("AND"):
                    break

    def read(self) -> tuple[str, ...]:
        self._match(optional=False)
        while self.accept("OPTIONAL"):
            self._match(optional=True)
        self.expect("RETURN")
        self.accept("DISTINCT")
        columns: list[str] = []
        while True:
            self._property()
            self.expect("AS")
            alias = self._name()
            if alias in columns:
                raise _invalid("Expected unique RETURN aliases")
            columns.append(alias)
            if not self.accept(","):
                break
        if self.accept("ORDER"):
            self.expect("BY")
            while True:
                if self._name() not in columns:
                    raise _invalid("ORDER BY requires a RETURN alias")
                if not self.accept("DESC"):
                    self.accept("ASC")
                if not self.accept(","):
                    break
        return tuple(columns)
