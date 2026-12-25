"""Paging shared by the ``devkit docs`` listings and their use cases (sentinel output: ``devkit_dist.adapters.cli``)."""

from __future__ import annotations

from collections.abc import Sequence

from devkit_core.base.errors import ArgumentError


# [SHARED: page topic=paging summary="Return one page of a list, limit 0 meaning all"]
# [USE_WHEN: "applying --limit and --offset to a result list"]
# [NOT_WHEN: "checking the values that the user passed"]
def page[T](items: Sequence[T], offset: int, limit: int) -> list[T]:
    """``items[offset:offset + limit]``; ``limit`` ``0`` means all from ``offset``."""
    return list(items[offset : offset + limit] if limit else items[offset:])


# [SHARED: check_page topic=paging summary="Refuse a negative --limit or --offset with a fix"]
# [USE_WHEN: "adding --limit and --offset to a listing command that can return every item"]
# [NOT_WHEN: "adding a listing command that must cap the page size"]
def check_page(limit: int, offset: int, *, item: str = "item") -> None:
    """Raise ``ArgumentError`` when ``limit`` or ``offset`` is negative; its fix calls each listed thing an ``item``."""
    if limit < 0 or offset < 0:
        raise ArgumentError(
            f"--limit {limit} --offset {offset}: must not be negative",
            target_files=["--limit", "--offset"],
            fix=f"Pass --limit 0 or more (0 returns every {item}) and --offset 0 or more",
        )
