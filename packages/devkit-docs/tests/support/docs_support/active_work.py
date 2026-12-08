"""Stub extension providers: register callables as one entry point group's only entries (``devkit.docs.active_work``
unless a test names another group, such as the status overlay group).

Fixture work IDs (SPEC-b, PROP-c, ...) are plain test data, not documents.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import pytest
from devkit_core.core import extensions

from devkit_docs.features.documents import ACTIVE_WORK_GROUP


@dataclass(frozen=True)
class Entry:
    name: str
    provider: Callable[..., object] | None

    @property
    def value(self) -> str:
        return f"tests:{self.name}"

    def load(self) -> Callable[..., object]:
        if self.provider is None:
            raise ImportError("no module named broken")
        return self.provider


def install(
    monkeypatch: pytest.MonkeyPatch, *, group: str = ACTIVE_WORK_GROUP, **providers: Callable[..., object] | None
) -> list[str]:
    """Register ``providers`` as the entries of ``group`` only (devkit's other groups still load); return the list of
    provider names in call order, appended on each call. A ``None`` provider is an entry that fails to load."""
    calls: list[str] = []

    def wrap(name: str, provider: Callable[..., object] | None) -> Callable[..., object] | None:
        if provider is None:
            return None

        def call(*args: object) -> object:
            calls.append(name)
            return provider(*args)

        return call

    entries = [Entry(name, wrap(name, provider)) for name, provider in providers.items()]
    real = extensions.metadata.entry_points
    stubbed = group

    def entry_points(*, group: str) -> object:
        return entries if group == stubbed else real(group=group)

    monkeypatch.setattr(extensions.metadata, "entry_points", entry_points)
    return calls


def item(work: str, kind: str, status: str, ref: str | None, *paths: tuple[str, str]) -> dict[str, object]:
    return {"id": work, "kind": kind, "status": status, "ref": ref, "paths": [{"path": p, "via": v} for p, v in paths]}


def returning(*items: dict[str, object], skipped: tuple[tuple[str, str], ...] = ()) -> Callable[..., object]:
    """A provider returning ``items`` and ``skipped``."""

    def provider(_root: object, _documents: object) -> object:
        return {"items": list(items), "skipped": [{"source": s, "reason": r} for s, r in skipped]}

    return provider
