"""Paging shared by the ``devkit docs`` listings and their use cases (sentinel output: ``devkit_dist.adapters.cli``)."""

from __future__ import annotations

from collections.abc import Sequence

from devkit_core.base.errors import ArgumentError


def page[T](items: Sequence[T], offset: int, limit: int) -> list[T]:
    """``items[offset:offset + limit]``; ``limit`` ``0`` means all from ``offset``."""
    return list(items[offset : offset + limit] if limit else items[offset:])


def check_page(limit: int, offset: int, *, item: str = "item") -> None:
    """Raise ``ArgumentError`` when ``limit`` or ``offset`` is negative; its fix calls each listed thing an ``item``."""
    if limit < 0 or offset < 0:
        raise ArgumentError(
            f"--limit {limit} --offset {offset}: must not be negative",
            target_files=["--limit", "--offset"],
            fix=f"Pass --limit 0 or more (0 returns every {item}) and --offset 0 or more",
        )
