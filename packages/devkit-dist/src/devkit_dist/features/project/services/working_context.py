"""Project personal Host notes into reminders or a single explicit inspection."""

from sys import maxsize
from typing import Any

from devkit_core.base.errors import ArgumentError

PAGE_SIZE = 5
SUMMARY_LIMIT = 120
_REMINDER = "Verify the original task, live ownership and current brief independently before acting."
_SUMMARY = (
    "task_id",
    "approach",
    "origin",
    "request",
    "assignment",
    "name",
    "brief",
    "instruction",
    "rationale",
    "completion",
    "completion_status",
    "pending",
    "outstanding",
    "next_action",
    "generation",
    "revision",
)


def _summary(row: dict[str, Any], index: int) -> dict[str, Any]:
    result = {}
    truncated = []
    for key in _SUMMARY:
        if key not in row or (key == "brief" and "instruction" in row):
            continue
        value = row[key]
        if len(str(value)) > SUMMARY_LIMIT:
            truncated.append(key)
            value = str(value)[: SUMMARY_LIMIT - 1] + "…"
        result[key] = value
    if "progress" in row:
        result["progress_hint"] = f"--detail --offset {index}"
    if truncated:
        result["truncated"] = truncated
        result["inspect"] = f"Before acting, repeat this refresh with --detail --offset {index} and verify the match."
    return result


def present(
    rows: list[dict[str, Any]],
    *,
    detail: bool = False,
    evidence: bool = False,
    offset: int | None = None,
    tagged: bool = False,
) -> dict[str, object]:
    """Page by the full task ID and name, so clipped labels still have an inspection route."""
    if offset is not None and (type(offset) is not int or not 0 <= offset <= maxsize):
        raise ArgumentError(f"Supply an integer from 0 through {maxsize} for --offset")
    ordered = sorted(rows, key=lambda row: (row["task_id"], row["name"]))
    total = len(ordered)
    start = offset or 0
    if detail or evidence:
        if start >= total or (offset is None and total != 1):
            raise ArgumentError("Inspect one match by name or supply --offset with the listed row's zero-based index")
        result = {"reminder": _REMINDER, **ordered[start]}
        if not evidence:
            result.pop("evidence", None)
        return result
    if total == 1 and not tagged and not start:
        return {"reminder": _REMINDER, **_summary(ordered[0], 0)}

    contexts = [_summary(row, i) for i, row in enumerate(ordered[start : start + PAGE_SIZE], start)]
    end = start + len(contexts)
    following = end if end < total else None
    return {
        "reminder": _REMINDER,
        "contexts": contexts,
        "more_decisions": following is not None,
        "page": {
            "total": total,
            "offset": start,
            "limit": PAGE_SIZE,
            "count": len(contexts),
            "next": following,
        },
    }
