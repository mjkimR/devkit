"""Fill one page of graph evidence within the record limit and the byte budget."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.models.graph import MAX_BYTES, encode

type Record = dict[str, Any]

# Leave room for notices, the total and the summary, page and continuation lines of the text form.
_RESERVE = 2_048


def _refusal(argument: str) -> ArgumentError:
    return ArgumentError(
        "A source locator or the selected view exceeds the graph output budget.",
        target_files=[argument],
        fix="Shorten the document ID, path or namespace that the command names and repeat it.",
    )


def start(key: str, context: Record, offset: int, limit: int, *, repeated: str = "") -> tuple[Record, int]:
    """An empty report and its byte budget. ``repeated`` is the argument that each continuation command prints."""
    report = {**context, key: [], "total": 0, "offset": offset, "limit": limit, "next": None, "truncated": False}
    budget = MAX_BYTES - _RESERVE - len(encode(report)) - 2 * len(encode(repeated))
    if budget < 0:
        raise _refusal(repeated or key)
    return report, budget


def finish(report: Record, key: str, total: int, *, omitted: bool) -> Record:
    """Refuse a page that would repeat its own offset as the next one."""
    following = report["offset"] + len(report[key])
    more = following < total
    if more and not report[key]:
        raise _refusal(key)
    report.update(total=total, next=following if more else None, truncated=more or omitted)
    return report


def fill(
    key: str,
    records: Iterable[Record],
    omit: Callable[[Record], Record],
    context: Record,
    *,
    total: int,
    offset: int,
    limit: int,
    repeated: str = "",
    overhead: int = 1,
) -> Record:
    """Add whole records in order. One that exceeds the budget alone keeps only its locator.

    ``overhead`` covers what the text form adds to each record.
    """
    report, budget = start(key, context, offset, limit, repeated=repeated)
    remaining = budget
    omitted = False
    for record in records:
        cost = len(encode(record)) + overhead
        if cost > budget:
            record = {**omit(record), "omitted": True}
            cost = len(encode(record)) + overhead
            omitted = True
        if cost > remaining:
            break
        remaining -= cost
        report[key].append(record)
    return finish(report, key, total, omitted=omitted)
