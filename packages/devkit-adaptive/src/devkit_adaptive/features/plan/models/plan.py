"""The resolved plan of one verification tier: its input, the matching checks with their environment, the tier's
roles and, for ``batch``, the document targets (CAP-DLV-adaptive-kernel ``resolved-plan``)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from devkit.advisory import AdvisoryError

from devkit_adaptive.features.extensions.models.schema import Check, Role

# Input modes: exactly one per run.
PATHS = "paths"
BASE = "base"
TASK = "task"

TASK_TIER = "task"
BATCH_TIER = "batch"
GATE_PREFIX = "gate:"

# The check environment (DESIGN-adaptive-extension-schema, "Check environment").
BASE_VARIABLE = "DEVKIT_ADAPTIVE_BASE"
CHANGED_VARIABLE = "DEVKIT_ADAPTIVE_CHANGED"

# The kernel roles a batch names: one independent review pass and the document step.
BATCH_ROLES = ("reviewer", "documenter")

# The project-owned current-context record, never a document target.
CONTEXT_RECORD = ".devkit/adaptive-dev.md"


@dataclass(frozen=True)
class PlanRequest:
    """What ``plan`` was asked: the tier (``task``, ``batch`` or ``gate:<name>``), exactly one input (``paths``,
    ``base`` or ``task``) and an optional unsynced bundle source read instead of the project's extensions."""

    tier: str
    paths: tuple[str, ...] = ()
    base: str | None = None
    task: str | None = None
    bundle: Path | None = None


@dataclass(frozen=True)
class PlannedCheck:
    """A check that applies to the changes, with the environment the Host sets when it runs ``argv`` (empty in
    ``--paths`` mode)."""

    check: Check
    env: tuple[tuple[str, str], ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {**self.check.to_dict(), "env": dict(self.env)}


@dataclass(frozen=True)
class PlannedRole:
    """A role the tier names, with the overlays extending it in merge order (none for a domain role)."""

    role: Role
    overlays: tuple[Role, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {**self.role.to_dict(), "overlays": [overlay.to_dict() for overlay in self.overlays]}


@dataclass(frozen=True)
class Owner:
    """A current document whose ``entrypoints`` cover a changed path."""

    id: str
    path: str

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "path": self.path}


@dataclass(frozen=True)
class DocumentTarget:
    """A changed path and the documents covering it, in ``devkit docs list`` order."""

    path: str
    owners: tuple[Owner, ...]

    def to_dict(self) -> dict[str, Any]:
        return {"path": self.path, "owners": [owner.to_dict() for owner in self.owners]}


@dataclass(frozen=True)
class Plan:
    """The resolved plan.

    ``mode`` is the input mode; ``base`` and ``head`` are full commit IDs outside ``--paths`` mode; ``changed`` the
    sorted unique changed (or given) paths; ``changed_file`` the absolute path of the written changed-path file
    outside ``--paths`` mode. ``documents`` and ``uncovered`` are set for the ``batch`` tier only; ``document_index``
    tells whether a document index was read for them (no index is read with ``--bundle --paths`` and no workspace
    root, so every changed path no ``docs.ignore`` prefix covers is uncovered). ``notices`` are the warnings to report.
    """

    tier: str
    mode: str
    changed: tuple[str, ...]
    checks: tuple[PlannedCheck, ...]
    roles: tuple[PlannedRole, ...]
    task: str | None = None
    base: str | None = None
    head: str | None = None
    changed_file: str | None = None
    documents: tuple[DocumentTarget, ...] | None = None
    uncovered: tuple[str, ...] | None = None
    document_index: bool = False
    notices: tuple[AdvisoryError, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "tier": self.tier,
            "input": self.mode,
            "task": self.task,
            "base": self.base,
            "head": self.head,
            "changed": list(self.changed),
            "changed_file": self.changed_file,
            "checks": [check.to_dict() for check in self.checks],
            "roles": [role.to_dict() for role in self.roles],
        }
        if self.documents is not None:
            data["documents"] = [target.to_dict() for target in self.documents]
            data["uncovered"] = list(self.uncovered or ())
            data["document_index"] = self.document_index
        return data
