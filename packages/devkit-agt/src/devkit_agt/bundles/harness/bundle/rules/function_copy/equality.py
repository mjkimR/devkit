"""When two Python functions are equal: their syntax trees after everything that only names or describes is removed."""

from __future__ import annotations

import ast
import copy
import hashlib
from dataclasses import dataclass

from devkit_agt.features.rules import FileFactsSource, JsonValue, capture_facts_dependency

SOURCE = capture_facts_dependency("RULE-function-copy.equality", __file__, module_name=__name__)


@dataclass(frozen=True, slots=True)
class Function:
    """A top-level function: ``start`` is its first line with decorators, ``nodes`` the size of the compared tree."""

    name: str
    start: int
    line: int
    nodes: int
    digest: str


def _outer_names(node: ast.AST) -> set[str]:
    return {name for item in ast.walk(node) if isinstance(item, ast.Global | ast.Nonlocal) for name in item.names}


def _local_names(node: ast.AST) -> set[str]:
    found: set[str] = set()
    for item in ast.walk(node):
        if isinstance(item, ast.arg):
            found.add(item.arg)
        elif isinstance(item, ast.Name) and isinstance(item.ctx, ast.Store | ast.Del):
            found.add(item.id)
        elif isinstance(item, ast.ExceptHandler | ast.MatchAs | ast.MatchStar) and item.name:
            found.add(item.name)
    return found - _outer_names(node)


class _Normalizer(ast.NodeTransformer):
    """Drops annotations and numbers local names in the order in which they appear."""

    def __init__(self, local: set[str]) -> None:
        self.local = local
        self.numbers: dict[str, str] = {}

    def _name(self, name: str) -> str:
        return self.numbers.setdefault(name, f"_{len(self.numbers)}") if name in self.local else name

    def visit_arg(self, node: ast.arg) -> ast.arg:
        node.annotation = None
        node.arg = self._name(node.arg)
        return node

    def visit_Name(self, node: ast.Name) -> ast.Name:
        node.id = self._name(node.id)
        return node

    def visit_AnnAssign(self, node: ast.AnnAssign) -> ast.AST | None:
        if node.value is None:
            return None  # a bare annotation has no effect in a function
        return self.visit(ast.Assign(targets=[node.target], value=node.value))

    def _named(self, node: ast.ExceptHandler | ast.MatchAs | ast.MatchStar) -> ast.AST:
        if node.name:
            node.name = self._name(node.name)
        return self.generic_visit(node)

    visit_ExceptHandler = visit_MatchAs = visit_MatchStar = _named

    def _function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.AST:
        node.returns = None
        return self.generic_visit(node)

    visit_FunctionDef = visit_AsyncFunctionDef = _function


def _compared(node: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.AST:
    tree = copy.deepcopy(node)  # the parsed module is shared by every rule
    tree.name = ""
    tree.decorator_list = []
    if ast.get_docstring(tree, clean=False) is not None:
        tree.body = tree.body[1:]
    return _Normalizer(_local_names(tree)).visit(tree)


def extract(source: FileFactsSource) -> tuple[Function, ...]:
    """The top-level functions of one file."""
    found: list[Function] = []
    for node in source.get_python_ast().body:
        if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        tree = _compared(node)
        digest = hashlib.blake2b(ast.dump(tree).encode("utf-8", "surrogatepass"), digest_size=16).hexdigest()
        start = min([node.lineno, *(item.lineno for item in node.decorator_list)])
        found.append(Function(node.name, start, node.lineno, sum(1 for _ in ast.walk(tree)), digest))
    return tuple(found)


def encode(functions: tuple[Function, ...]) -> JsonValue:
    return [[item.name, item.start, item.line, item.nodes, item.digest] for item in functions]


def decode(value: JsonValue) -> tuple[Function, ...]:
    if not isinstance(value, list):
        raise ValueError("expected a list of functions")
    found: list[Function] = []
    for item in value:
        match item:
            case [str() as name, int() as start, int() as line, int() as nodes, str() as digest]:
                found.append(Function(name, start, line, nodes, digest))
            case _:
                raise ValueError("expected [name, start, line, nodes, digest]")
    return tuple(found)
