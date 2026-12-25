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


_CLASS = "<class>"  # marks the scope of a class body; no identifier
_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
_COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _bound(nodes: list[ast.AST]) -> set[str]:
    """The names that ``nodes`` bind in their own scope; the bodies of nested scopes are left out."""
    found: set[str] = set()
    outer: set[str] = set()
    pending = list(nodes)
    while pending:
        node = pending.pop()
        if isinstance(node, _COMPREHENSIONS):  # only a walrus in it binds outside
            pending += [item for item in ast.walk(node) if isinstance(item, ast.NamedExpr)]
            continue
        if isinstance(node, ast.Lambda):
            pending += [item for item in (*node.args.defaults, *node.args.kw_defaults) if item is not None]
            continue
        if isinstance(node, _FUNCTIONS):
            found.add(node.name)
            pending += [*node.decorator_list, *node.args.defaults, *(item for item in node.args.kw_defaults if item)]
            continue
        if isinstance(node, ast.ClassDef):  # its name is visible at run time, so it stays as written
            pending += [*node.decorator_list, *node.bases, *(item.value for item in node.keywords)]
            continue
        if isinstance(node, ast.Global | ast.Nonlocal):
            outer |= set(node.names)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store | ast.Del):
            found.add(node.id)
        elif isinstance(node, ast.ExceptHandler | ast.MatchAs | ast.MatchStar) and node.name:
            found.add(node.name)
        elif isinstance(node, ast.MatchMapping) and node.rest:
            found.add(node.rest)
        elif isinstance(node, ast.Import | ast.ImportFrom):
            found |= {item.asname or item.name for item in node.names if item.asname or "." not in item.name}
        pending += ast.iter_child_nodes(node)
    return found - outer


def _parameters(node: ast.arguments) -> set[str]:
    named = [*node.posonlyargs, *node.args, *node.kwonlyargs, *(item for item in (node.vararg, node.kwarg) if item)]
    return {item.arg for item in named}


class _Normalizer(ast.NodeTransformer):
    """Drops annotations and numbers each local name in its scope, in the order in which names appear.

    A scope maps its names to numbers. A name that no scope binds comes from outside the function and stays as written, and
    so does a name declared ``global`` and every name that a class body binds.
    """

    def __init__(self) -> None:
        self.scopes: list[dict[str, str | None]] = []
        self.count = 0

    def _name(self, name: str) -> str:
        for scope in reversed(self.scopes):
            if name in scope:
                if scope[name] is None:
                    scope[name] = f"_{self.count}"
                    self.count += 1
                return scope[name] or name
        return name

    def _inside(self, names: set[str], nodes: list[ast.AST]) -> dict[str, str | None]:
        """The scope of ``nodes``; a ``global`` name resolves to itself, past every enclosing scope."""
        scope: dict[str, str | None] = dict.fromkeys(names | _bound(nodes))
        pending = list(nodes)
        while pending:
            node = pending.pop()
            if isinstance(node, ast.Global):
                scope |= {name: name for name in node.names}
            if not isinstance(node, (*_FUNCTIONS, ast.Lambda, ast.ClassDef)):
                pending += ast.iter_child_nodes(node)
        return scope

    def _list(self, nodes: list) -> list:
        return [found for node in nodes if (found := self.visit(node)) is not None]

    def visit_arg(self, node: ast.arg) -> ast.arg:
        node.annotation = None
        node.arg = self._name(node.arg)
        return node

    def visit_Name(self, node: ast.Name) -> ast.Name:
        node.id = self._name(node.id)
        return node

    def visit_Nonlocal(self, node: ast.Nonlocal) -> ast.Nonlocal:
        node.names = [self._name(name) for name in node.names]
        return node

    def visit_alias(self, node: ast.alias) -> ast.alias:
        if node.asname or "." not in node.name:
            node.asname = self._name(node.asname or node.name)
        return node

    def visit_AnnAssign(self, node: ast.AnnAssign) -> ast.AST | None:
        if self.scopes and _CLASS in self.scopes[-1]:  # a class body, where annotations have an effect
            return self.generic_visit(node)
        if node.value is None:
            return None
        return self.visit(ast.Assign(targets=[node.target], value=node.value))

    def _named(self, node: ast.ExceptHandler | ast.MatchAs | ast.MatchStar) -> ast.AST:
        if node.name:
            node.name = self._name(node.name)
        return self.generic_visit(node)

    visit_ExceptHandler = visit_MatchAs = visit_MatchStar = _named

    def visit_MatchMapping(self, node: ast.MatchMapping) -> ast.AST:
        if node.rest:
            node.rest = self._name(node.rest)
        return self.generic_visit(node)

    def _defaults(self, node: ast.arguments) -> None:
        node.defaults = self._list(node.defaults)
        node.kw_defaults = [self.visit(item) if item is not None else None for item in node.kw_defaults]

    def _signature(self, node: ast.arguments) -> None:
        """The parameters, visited inside the scope; the defaults were visited outside."""
        for item in (*node.posonlyargs, *node.args, node.vararg, *node.kwonlyargs, node.kwarg):
            if item is not None:
                self.visit(item)

    def function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.AST:
        """A function without its own name and decorators, which the caller handles."""
        self._defaults(node.args)
        node.returns = None
        self.scopes.append(self._inside(_parameters(node.args), list(node.body)))
        self._signature(node.args)
        node.body = self._list(node.body)
        self.scopes.pop()
        return node

    def _function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.AST:
        node.name = self._name(node.name)
        node.decorator_list = self._list(node.decorator_list)
        return self.function(node)

    visit_FunctionDef = visit_AsyncFunctionDef = _function

    def visit_Lambda(self, node: ast.Lambda) -> ast.AST:
        self._defaults(node.args)
        self.scopes.append(self._inside(_parameters(node.args), [node.body]))
        self._signature(node.args)
        node.body = self.visit(node.body)
        self.scopes.pop()
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.AST:
        node.decorator_list = self._list(node.decorator_list)
        node.bases = self._list(node.bases)
        node.keywords = self._list(node.keywords)
        names = _bound(list(node.body))
        body: dict[str, str | None] = {name: name for name in (*names, _CLASS)}
        self.scopes.append(body)
        node.body = self._list(node.body)
        self.scopes.pop()
        return node

    def _comprehension(self, node: ast.ListComp | ast.SetComp | ast.DictComp | ast.GeneratorExp) -> ast.AST:
        first = node.generators[0]
        first.iter = self.visit(first.iter)  # evaluated outside
        self.scopes.append(dict.fromkeys(_bound([item.target for item in node.generators])))
        for number, item in enumerate(node.generators):
            if number:
                item.iter = self.visit(item.iter)
            item.target = self.visit(item.target)
            item.ifs = self._list(item.ifs)
        if isinstance(node, ast.DictComp):
            node.key, node.value = self.visit(node.key), self.visit(node.value)
        else:
            node.elt = self.visit(node.elt)
        self.scopes.pop()
        return node

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _comprehension


def _compared(node: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.AST:
    tree = copy.deepcopy(node)  # the parsed module is shared by every rule
    tree.name = ""
    tree.decorator_list = []
    if ast.get_docstring(tree, clean=False) is not None:
        tree.body = tree.body[1:]
    return _Normalizer().function(tree)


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
