"""Explain the wider purposes of selected Intent records without granting adoption."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from devkit_docs.features.documents.models.choices import Source
from devkit_docs.features.documents.models.markdown import body_start, visible_lines
from devkit_docs.features.documents.models.namespace import GLOBAL, NAMESPACE_NAME
from devkit_docs.features.documents.services.choices import Choice, ChoiceReader


@dataclass(frozen=True, order=True)
class Purpose:
    child: str
    parent: str
    path: str
    line: int
    parent_path: str
    status: str


def _links(reader: ChoiceReader, child: Source) -> Iterator[Purpose]:
    text = reader.texts[child.path]
    start, first = body_start(text)
    section = 0
    inside = False
    for line in visible_lines(text, start=start, first_line=first):
        where = f"{child.path}:{line.number}"
        if re.match(r" {0,3}#{1,6}(?:\s|$)", line.text):
            inside = bool(re.fullmatch(r" {0,3}##\s+Purpose(?:\s+#+)?\s*", line.text))
            if inside:
                if section:
                    reader.warn(where, f"duplicate Purpose section, combine with line {section}")
                else:
                    section = line.number
            continue
        if not inside or not re.match(r"Advances(?:\s*:|\s+\S+/intent/\S+\s*$)", line.text):
            continue
        match = re.fullmatch(r"Advances:\s+([^/\s]+)/intent/([^/#\s]+)\s*", line.text)
        if not match or not NAMESPACE_NAME.fullmatch(match[1]):
            reader.warn(where, "malformed Advances declaration, use Advances: <root>/intent/<stem>")
            continue
        target = f"{match[1]}/intent/{match[2]}"
        if match[1] not in {GLOBAL, child.namespace}:
            reader.warn(where, f"out-of-scope purpose {target}, use this root or global")
            continue
        if not reader.owners.get(target):
            reader.warn(where, f"missing purpose {target}")
            continue
        try:
            parent = reader.resolve(target)
        except ValueError as exc:
            reader.warn(where, f"ambiguous purpose: {exc}")
            continue
        yield Purpose(child.name, target, child.path, line.number, parent.path, parent.status)


def _components(graph: dict[str, list[Purpose]]) -> dict[str, str]:
    """Kosaraju's two passes, with an explicit stack for arbitrarily deep purpose chains."""
    reverse: dict[str, list[str]] = defaultdict(list)
    seen: set[str] = set()
    finished: list[str] = []
    for root in graph:
        stack = [(root, False)]
        while stack:
            node, leaving = stack.pop()
            if leaving:
                finished.append(node)
            elif node not in seen:
                seen.add(node)
                stack.append((node, True))
                for edge in graph[node]:
                    reverse[edge.parent].append(node)
                    stack.append((edge.parent, False))

    component: dict[str, str] = {}
    for root in reversed(finished):
        pending = [root]
        while pending:
            node = pending.pop()
            if node not in component:
                component[node] = root
                pending.extend(reverse[node])
    return component


def _owners(items: Iterable[Choice]) -> set[str]:
    return {item.passage.owner.partition("#")[0] for item in items if "/intent/" in item.passage.owner}


def purposes(reader: ChoiceReader, items: list[Choice]) -> list[Purpose]:
    """Diagnose the whole selection, then follow only valid edges from this page."""
    graph: dict[str, list[Purpose]] = {}
    pending = sorted(_owners(reader.rows))
    while pending:
        name = pending.pop()
        if name not in graph:
            try:
                child = reader.resolve(name)
            except ValueError as exc:
                reader.warn(name, str(exc))
                continue
            graph[name] = list(_links(reader, child))
            pending.extend(edge.parent for edge in graph[name])

    component = _components(graph)
    valid: dict[str, list[Purpose]] = defaultdict(list)
    for edges in graph.values():
        for edge in edges:
            if component[edge.child] == component[edge.parent]:
                reader.warn(f"{edge.path}:{edge.line}", f"cyclic purpose {edge.child} -> {edge.parent}")
            else:
                valid[edge.child].append(edge)

    reachable = _owners(items)
    pending = list(reachable)
    result = []
    while pending:
        for edge in valid[pending.pop()]:
            result.append(edge)
            if edge.parent not in reachable:
                reachable.add(edge.parent)
                pending.append(edge.parent)
    return sorted(result)
