"""Portable evidence for a single development request."""

from dataclasses import dataclass
from typing import Literal

from devkit.advisory import Actor, Retry
from devkit_core.base.errors import DevkitCoreError

from .development import DevelopmentApproach


class TaskApproachUnresolvedError(DevkitCoreError):
    code = "TASK_APPROACH_UNRESOLVED"
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX
    input_error = True
    fix = (
        "Recover the matching active task ID and original evidence, then continue without entry. "
        "For a separate request, start with a fresh task ID."
    )


@dataclass(frozen=True)
class TaskApproach:
    task_id: str
    approach: Literal["sdd", "adaptive-dev"]
    origin: str


@dataclass(frozen=True)
class TaskApproachResult:
    project: DevelopmentApproach
    task: TaskApproach
