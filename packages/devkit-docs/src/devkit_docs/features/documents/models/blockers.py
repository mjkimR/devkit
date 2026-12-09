"""The data of the blockers overlay (``CAP-DOCS-document-lookup`` section 3.9).

A ``devkit.docs.blockers`` provider returns plain data, so the group stays workflow-neutral:

    {"items": [{"id", "kind": "problem" | "question" | "dependency" | "feedback", "summary", "source",
                "paths": [str, ...]}],
     "skipped": [{"source", "reason"}]}

``provider_result`` reads it or raises ``ValueError`` naming the first problem for anything else, with each
``summary`` collapsed to one line; ``Blocker`` is one blocker with the IDs of the indexed documents it attaches to.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

KINDS = ("problem", "question", "dependency", "feedback")


@dataclass(frozen=True)
class Blocker:
    """One blocker: what holds the ``documents`` (document IDs, ordered) up, as one ``source`` reported it."""

    id: str
    kind: str
    summary: str
    source: str
    documents: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "kind": self.kind,
            "summary": self.summary,
            "source": self.source,
            "documents": list(self.documents),
        }


@dataclass(frozen=True)
class ProvidedBlocker:
    """One blocker as a provider reported it: its workspace-relative target paths in reported order."""

    id: str
    kind: str
    summary: str
    source: str
    paths: tuple[str, ...]


@dataclass(frozen=True)
class ProvidedBlockers:
    """A provider's validated result: its blockers and the ``(source, reason)`` pairs it skipped."""

    items: tuple[ProvidedBlocker, ...]
    skipped: tuple[tuple[str, str], ...]


def _text(value: object, what: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{what} must be nonempty text")
    return value


def _list(mapping: Mapping[object, object], key: str, where: str = "") -> list[object]:
    value = mapping.get(key, [])
    if not isinstance(value, list):
        raise ValueError(f"{where}{key} must be a list")
    return value


def _item(position: int, raw: object) -> ProvidedBlocker:
    where = f"items[{position}]"
    if not isinstance(raw, Mapping):
        raise ValueError(f"{where} must be a mapping")
    identifier = _text(raw.get("id"), f"{where}.id")
    kind = _text(raw.get("kind"), f"{where}.kind")
    if kind not in KINDS:
        raise ValueError(f"{where}.kind must be one of {', '.join(KINDS)}")
    summary = " ".join(_text(raw.get("summary"), f"{where}.summary").split())
    source = _text(raw.get("source"), f"{where}.source")
    paths = tuple(
        _text(entry, f"{where}.paths[{index}]") for index, entry in enumerate(_list(raw, "paths", f"{where}."))
    )
    return ProvidedBlocker(identifier, kind, summary, source, paths)


def provider_result(returned: object) -> ProvidedBlockers:
    """``returned`` read as a provider's result; ``ValueError`` naming the first problem when it is malformed."""
    if not isinstance(returned, Mapping):
        raise ValueError(f"returned {type(returned).__name__}, expected a mapping with items and skipped")
    items = tuple(_item(position, raw) for position, raw in enumerate(_list(returned, "items")))
    skipped: list[tuple[str, str]] = []
    for position, raw in enumerate(_list(returned, "skipped")):
        if not isinstance(raw, Mapping):
            raise ValueError(f"skipped[{position}] must be a mapping")
        skipped.append(
            (
                _text(raw.get("source"), f"skipped[{position}].source"),
                _text(raw.get("reason"), f"skipped[{position}].reason"),
            )
        )
    return ProvidedBlockers(items, tuple(skipped))
