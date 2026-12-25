"""Boundary records, audit findings and the result a boundary operation returns.

The record format belongs to DESIGN-adaptive-extension-schema (section "Boundary record"): ``schema``, ``task``,
``worktree``, ``head``, ``scope``, ``commit``, ``dirty_at_assign`` and ``recorded_at``. Schema 1 holds literal
prefixes only; schema 2 holds at least one pattern, so a reader that knows only schema 1 refuses it instead of
reading a pattern as a literal path.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from devkit.advisory import AdvisoryError

from devkit_adaptive.utils import patterns

LITERAL_SCHEMA = 1
PATTERN_SCHEMA = 2
TASK_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
_DIGEST = re.compile(r"[0-9a-f]{64}")

# Audit finding kinds (CAP-DLV-adaptive-kernel#boundary-audit).
OUTSIDE_SCOPE = "outside-scope"
HUB_ONLY = "hub-only"
COMMIT_NOT_GRANTED = "commit-not-granted"
DIRTY_AT_ASSIGN_CHANGED = "dirty-at-assign-changed"
HEAD_NOT_DESCENDANT = "head-not-descendant"


@dataclass(frozen=True)
class BoundaryRecord:
    """One task's recorded boundary; ``dirty_at_assign`` maps each path dirty at snapshot to the SHA-256 hex digest
    of its content, or ``None`` when the path did not exist as a file."""

    task: str
    worktree: str
    head: str
    scope: tuple[str, ...]
    commit: bool
    dirty_at_assign: dict[str, str | None]
    recorded_at: str

    @property
    def schema(self) -> int:
        """``2`` when a scope entry is a pattern, else ``1``."""
        return PATTERN_SCHEMA if any(patterns.is_pattern(entry) for entry in self.scope) else LITERAL_SCHEMA

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "task": self.task,
            "worktree": self.worktree,
            "head": self.head,
            "scope": list(self.scope),
            "commit": self.commit,
            "dirty_at_assign": dict(self.dirty_at_assign),
            "recorded_at": self.recorded_at,
        }

    @classmethod
    def from_dict(cls, data: object, task: str) -> BoundaryRecord:
        """The record of ``data`` read from ``<task>.json``; ``ValueError`` when it is not a schema 1 or 2 record of
        ``task`` whose schema matches its scope entries."""
        if not isinstance(data, dict) or set(data) != {
            "schema",
            "task",
            "worktree",
            "head",
            "scope",
            "commit",
            "dirty_at_assign",
            "recorded_at",
        }:
            raise ValueError("not a boundary record object")
        scope, dirty = data["scope"], data["dirty_at_assign"]
        if (
            data["schema"] not in (LITERAL_SCHEMA, PATTERN_SCHEMA)
            or data["task"] != task
            or not isinstance(data["worktree"], str)
            or not data["worktree"]
            or not isinstance(data["head"], str)
            or not _COMMIT.fullmatch(data["head"])
            or not isinstance(scope, list)
            or not scope
            or not all(isinstance(entry, str) and entry for entry in scope)
            or not isinstance(data["commit"], bool)
            or not isinstance(dirty, dict)
            or not all(
                isinstance(path, str) and (digest is None or (isinstance(digest, str) and _DIGEST.fullmatch(digest)))
                for path, digest in dirty.items()
            )
            or not isinstance(data["recorded_at"], str)
        ):
            raise ValueError("invalid boundary record field")
        try:
            entries = [patterns.validate(entry) if patterns.is_pattern(entry) else entry for entry in scope]
        except ValueError as exc:
            raise ValueError(f"invalid boundary record scope pattern: {exc}") from None
        record = cls(
            task=task,
            worktree=data["worktree"],
            head=data["head"],
            scope=tuple(scope),
            commit=data["commit"],
            dirty_at_assign=dict(dirty),
            recorded_at=data["recorded_at"],
        )
        if entries != scope or record.schema != data["schema"]:
            raise ValueError("boundary record scope entries are not normalized or do not match its schema")
        return record


@dataclass(frozen=True)
class Finding:
    """One audit finding: ``path`` for a path finding, ``commit`` (the worktree HEAD) for a commit finding."""

    kind: str
    path: str | None = None
    commit: str | None = None

    def subject(self) -> str:
        return self.path if self.path is not None else str(self.commit)

    def to_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, "path": self.path, "commit": self.commit}


@dataclass(frozen=True)
class TaskChanges:
    """What a task's worktree changed since its recorded HEAD.

    ``descendant`` tells whether the current ``head`` descends from ``record.head``; ``committed`` holds the paths
    of ``record.head..head`` (empty when not a descendant), ``uncommitted`` every uncommitted or untracked path (both
    names of a rename) except a dirty-at-assignment path whose digest is unchanged, plus each dirty-at-assignment path
    whose digest changed (also when it is clean now), and ``changed`` both, sorted. ``others`` holds the paths left out
    of these because another recorded task of the same worktree changed them inside its own scope, by that task.
    """

    record: BoundaryRecord
    head: str
    descendant: bool
    commits: int
    committed: tuple[str, ...]
    uncommitted: tuple[str, ...]
    dirty_at_assign_changed: tuple[str, ...]
    notices: tuple[AdvisoryError, ...] = ()
    others: tuple[tuple[str, tuple[str, ...]], ...] = ()

    @property
    def changed(self) -> tuple[str, ...]:
        return tuple(sorted({*self.committed, *self.uncommitted}))


@dataclass
class Result:
    """A command's payload, its warnings (``notices``) and its findings (``errors``, exit ``1``)."""

    payload: dict[str, Any]
    notices: list[AdvisoryError] = field(default_factory=list)
    errors: list[AdvisoryError] = field(default_factory=list)
