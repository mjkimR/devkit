"""The data of the active-work overlay (``CAP-DOCS-document-lookup`` section 3.7).

A ``devkit.docs.active_work`` provider returns plain data, so the group stays workflow-neutral:

    {"items": [{"id", "kind": "proposal" | "spec", "status", "ref": str | None,
                "paths": [{"path", "via": "targets" | "reconcile" | "owns"}]}],
     "skipped": [{"source", "reason"}]}

``provider_result`` reads it or raises ``ValueError`` for anything else; ``WorkItem`` is one item attached to one
document, with the ``via`` of the path that matched it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

KINDS = ("proposal", "spec")
VIAS = ("targets", "reconcile", "owns")


@dataclass(frozen=True)
class WorkItem:
    """One active proposal or spec on one document: ``ref`` is the branch it was read from (``None`` for the current
    checkout), ``via`` how the matched path was declared."""

    id: str
    kind: str
    status: str
    ref: str | None
    via: str

    @property
    def order(self) -> tuple[str, str]:
        return (self.id, self.ref or "")

    def to_dict(self) -> dict[str, object]:
        return {"id": self.id, "kind": self.kind, "status": self.status, "ref": self.ref, "via": self.via}


@dataclass(frozen=True)
class ProvidedItem:
    """One item as a provider reported it: its targets as ``(path, via)`` pairs in reported order."""

    id: str
    kind: str
    status: str
    ref: str | None
    paths: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class ProvidedWork:
    """A provider's validated result: its items and the ``(source, reason)`` pairs it skipped."""

    items: tuple[ProvidedItem, ...]
    skipped: tuple[tuple[str, str], ...]


def _text(value: object, what: str, *, empty: bool = False) -> str:
    if not isinstance(value, str) or (not empty and not value.strip()):
        raise ValueError(f"{what} must be {'text' if empty else 'nonempty text'}")
    return value


def _list(mapping: Mapping[object, object], key: str) -> list[object]:
    value = mapping.get(key, [])
    if not isinstance(value, list):
        raise ValueError(f"{key} must be a list")
    return value


def _item(position: int, raw: object) -> ProvidedItem:
    where = f"items[{position}]"
    if not isinstance(raw, Mapping):
        raise ValueError(f"{where} must be a mapping")
    kind = _text(raw.get("kind"), f"{where}.kind")
    if kind not in KINDS:
        raise ValueError(f"{where}.kind must be one of {', '.join(KINDS)}")
    ref = raw.get("ref")
    if ref is not None:
        ref = _text(ref, f"{where}.ref")
    paths: list[tuple[str, str]] = []
    for index, entry in enumerate(_list(raw, "paths")):
        if not isinstance(entry, Mapping):
            raise ValueError(f"{where}.paths[{index}] must be a mapping")
        via = _text(entry.get("via"), f"{where}.paths[{index}].via")
        if via not in VIAS:
            raise ValueError(f"{where}.paths[{index}].via must be one of {', '.join(VIAS)}")
        paths.append((_text(entry.get("path"), f"{where}.paths[{index}].path"), via))
    return ProvidedItem(
        id=_text(raw.get("id"), f"{where}.id"),
        kind=kind,
        status=_text(raw.get("status"), f"{where}.status", empty=True),
        ref=ref,
        paths=tuple(paths),
    )


def provider_result(returned: object) -> ProvidedWork:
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
    return ProvidedWork(items, tuple(skipped))
