"""Current Knowledge spellings and evidence, one sense per page or valid entry."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

import yaml
from devkit_agt.features.rules.models.markdown import LineKind, scan
from devkit_core.base.errors import ArgumentError
from devkit_core.core import safe_compose
from devkit_core.core.frontmatter import locate
from yaml.constructor import SafeConstructor

from devkit_docs.base.errors import DocumentInvalidWarning
from devkit_docs.features.documents.models.ids import is_knowledge_topic
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.models.parse import FieldNode
from devkit_docs.features.documents.repositories.index import DocumentIndex


@dataclass(frozen=True)
class Passage:
    text: str
    line: int
    column: int = 0


@dataclass(frozen=True)
class Sense:
    document: Document
    address: str
    line: int
    spellings: tuple[Passage, ...]
    meaning: Passage
    situations: tuple[Passage, ...]
    body: tuple[Passage, ...]


def check_topic(topic: str | None, *, knowledge_only: bool = True) -> None:
    if topic is not None and (not knowledge_only or not is_knowledge_topic(topic)):
        raise ArgumentError(
            f"--topic {topic!r} requires knowledge alone and a valid topic other than 'materials'",
            target_files=["--topic"],
            fix="Select knowledge alone with a lowercase topic such as animation",
        )


def _values(lines: Sequence[Passage], *labels: str) -> tuple[Passage, ...]:
    return tuple(
        Passage(value, row.line)
        for row in lines
        if row.text.startswith(labels) and (value := row.text.partition(":")[2].strip())
    )


def _locations(header: str) -> dict[str, FieldNode]:
    """Keep the winning node of each field, including merge keys and explicit overrides."""
    root = safe_compose(header)
    assert isinstance(root, yaml.MappingNode)
    SafeConstructor().flatten_mapping(root)
    return {key.value: (key, value) for key, value in root.value if isinstance(key, yaml.ScalarNode)}


def _page(document: Document, text: str, body: tuple[Passage, ...]) -> Sense:
    block = locate(text)
    assert block is not None
    nodes = _locations(block.header)
    start = text.count("\n", 0, block.header_start) + 1

    def line(name: str) -> int:
        return start + nodes[name][0].start_mark.line if name in nodes else start

    def items(name: str) -> tuple[Passage, ...]:
        if name not in nodes or not isinstance(nodes[name][1], yaml.SequenceNode):
            return ()
        return tuple(
            Passage(item.value, start + item.start_mark.line, item.start_mark.column)
            for item in nodes[name][1].value
            if isinstance(item, yaml.ScalarNode) and item.value.strip()
        )

    return Sense(
        document,
        document.id,
        line("id"),
        (
            Passage(document.title, line("title"), nodes["title"][0].start_mark.column if "title" in nodes else 0),
            *items("terms"),
            *_values(body, "Equivalent:"),
        ),
        Passage(document.summary, line("summary")),
        items("when"),
        body,
    )


def senses(index: DocumentIndex, documents: Iterable[Document], notices: list[DocumentInvalidWarning]) -> list[Sense]:
    """Validate document identities across the repository before checking selected local keys."""
    selected = list(documents)
    for document in selected:
        index.lookup(document.id)
    result = []
    for document in selected:
        text = index.knowledge_text[document.path]
        block = locate(text)
        assert block is not None
        body = tuple(
            Passage(row.text.strip(), row.number)
            for row in scan(text, start=block.end, first_line=block.body_line)
            if row.kind is LineKind.PROSE and row.text.strip()
        )
        if document.knowledge_type != "glossary":
            result.append(_page(document, text, body))
            continue
        numbers = [row.line for row in body]
        seen: set[str] = set()
        for entry in document.entries:
            address = index.entry_id(document, entry)
            if entry.valid:
                if address in seen:
                    index.lookup_entry(address)  # Share the direct lookup's duplicate diagnostic.
                seen.add(address)
            lines = body[bisect_right(numbers, entry.line) : bisect_left(numbers, entry.end_line + 1)]
            definitions = _values(lines, "Definition:")
            if not entry.valid or not definitions:
                issue = "invalid entry heading" if not entry.valid else "missing Definition"
                notices.append(
                    DocumentInvalidWarning(f"{document.path}:{entry.line}: {issue}", target_files=[document.path])
                )
                continue
            result.append(
                Sense(
                    document,
                    address,
                    entry.line,
                    (Passage(entry.name, entry.line), *_values(lines, "Terms:", "Equivalent:")),
                    definitions[0],
                    _values(lines, "When:"),
                    lines,
                )
            )
    return result


def declaration_line(index: DocumentIndex, document: Document) -> int:
    """Direct parent pins have no separate sense."""
    text = index.knowledge_text[document.path]
    block = locate(text)
    assert block is not None
    return text.count("\n", 0, block.header_start) + 1 + _locations(block.header)["id"][0].start_mark.line
