"""Resolve a new task or verify the evidence carried by its caller."""

import json
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_dist.features.project.models.development import DevelopmentApproach
from devkit_dist.features.project.models.task_approach import (
    TaskApproach,
    TaskApproachResult,
    TaskApproachUnresolvedError,
)
from devkit_dist.features.project.repositories.local_config import read_effective_config

_ENTRIES: dict[str, Literal["sdd", "adaptive-dev"]] = {"/spec": "sdd", "/adaptive-dev": "adaptive-dev"}


class ResolveTaskApproach(BaseUseCase):
    """Check checkout policy before interpreting any caller-supplied task data."""

    def execute(self, root: Path, request: bytes | str | Mapping[str, object]) -> TaskApproachResult:
        config = read_effective_config(root)
        project = DevelopmentApproach(config.values["development"]["approach"], config.sources["development.approach"])
        return TaskApproachResult(project, _resolve(project, _decode(request)))


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ArgumentError("Task request contains a duplicate JSON field")
    return data


def _decode(request: object) -> Mapping[str, object]:
    try:
        if isinstance(request, bytes):
            request = request.decode("utf-8")
        if isinstance(request, str):
            request = json.loads(request, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        raise ArgumentError("Supply one UTF-8 JSON object for task resolution") from None
    if not isinstance(request, Mapping) or not all(isinstance(key, str) for key in request):
        raise ArgumentError("Task request must be an object")
    return request


def _task_id(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", value):
        raise ArgumentError("Use 1 to 128 ASCII letters, digits, dots, underscores or hyphens for task_id")
    return value


def _reference(value: object) -> TaskApproach:
    if (
        not isinstance(value, Mapping)
        or not all(isinstance(key, str) for key in value)
        or set(value) != {"task_id", "approach", "origin"}
    ):
        raise ArgumentError("Each evidence object must contain only task_id, approach and origin")
    approach, origin = value["approach"], value["origin"]
    if not isinstance(approach, str) or approach not in ("sdd", "adaptive-dev") or not isinstance(origin, str):
        raise ArgumentError("Use sdd or adaptive-dev and a string origin")
    if origin not in (".devkit/config.toml", "legacy-record", "legacy-confirmed"):
        expected = "sdd" if origin == "default" else _ENTRIES.get(origin)
        if approach != expected:
            raise ArgumentError("Evidence origin must match the original approach")
    return TaskApproach(_task_id(value["task_id"]), approach, origin)


def _resolve(project: DevelopmentApproach, data: Mapping[str, object]) -> TaskApproach:
    mode = data.get("mode")
    if (
        not isinstance(mode, str)
        or mode not in ("new", "continue")
        or set(data) - {"mode", "task_id", "entry", "state", "evidence"}
    ):
        raise ArgumentError("Use mode new or continue and only supported task request fields")
    entry = data.get("entry")
    if "entry" in data and (not isinstance(entry, str) or entry not in _ENTRIES):
        raise ArgumentError("Use /spec or /adaptive-dev for entry")
    if mode == "new":
        if "state" in data or "evidence" in data:
            raise ArgumentError("Only a continuation accepts state or evidence")
        task_id = _task_id(data.get("task_id"))
        if isinstance(entry, str):
            return TaskApproach(task_id, _ENTRIES[entry], entry)
        return TaskApproach(task_id, project.approach, project.source)

    # Validate every supplied field before deciding whether the evidence is sufficient.
    task_id = _task_id(data["task_id"]) if "task_id" in data else None
    state = data.get("state")
    if "state" in data and (not isinstance(state, str) or state not in ("active", "finished", "unknown")):
        raise ArgumentError("Use active, finished or unknown for state")
    evidence = data.get("evidence", [])
    if not isinstance(evidence, list):
        raise ArgumentError("Supply evidence as an array of task objects")
    references = [_reference(item) for item in evidence]
    if entry or state != "active" or not references or task_id != references[0].task_id:
        raise TaskApproachUnresolvedError("Continuation requires matching active task evidence and no entry")
    if any(item != references[0] for item in references):
        raise TaskApproachUnresolvedError("The supplied task references disagree")
    return references[0]
