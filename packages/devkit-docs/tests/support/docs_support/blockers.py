"""Stub blocker providers for the ``devkit.docs.blockers`` group (register them with
``docs_support.active_work.install(monkeypatch, group=BLOCKERS_GROUP, ...)``).

Fixture blocker IDs (B1, B2, ...) and sources are plain test data, not documents.
"""

from __future__ import annotations

from collections.abc import Callable

from devkit_docs.features.documents import BLOCKERS_GROUP

__all__ = ["BLOCKERS_GROUP", "blocker", "reporting"]


def blocker(identifier: str, kind: str, summary: str, source: str, *paths: str) -> dict[str, object]:
    return {"id": identifier, "kind": kind, "summary": summary, "source": source, "paths": list(paths)}


def reporting(*items: dict[str, object], skipped: tuple[tuple[str, str], ...] = ()) -> Callable[..., object]:
    """A provider returning ``items`` and ``skipped``."""

    def provider(_root: object, _documents: object) -> object:
        return {"items": list(items), "skipped": [{"source": s, "reason": r} for s, r in skipped]}

    return provider
