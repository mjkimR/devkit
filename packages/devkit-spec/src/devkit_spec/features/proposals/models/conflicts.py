"""Results and advisories of ``devkit spec proposal settle-conflicts`` (``CAP-DLV-proposal-handoff`` rules 3-5).

The side names follow the base-merge recovery, which merges the base branch into the task branch: ``task`` is
``HEAD`` (stage 2), ``base`` is ``MERGE_HEAD`` (stage 3).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from devkit.advisory import AdvisoryError, Level
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_spec.base.errors import SpecError

TASK = "task"
BASE = "base"

CONTENT = "content"  # the kept side's committed stage was staged
DELETED = "deleted"  # the kept side deleted the path

# Reasons a path stays unmerged.
REASON_CONTENT = "content"  # neither side's change is ID-only
NO_BASE = "no-base"  # no merge-base stage (an add/add conflict)
UNREADABLE = "unreadable"  # no side is ID-only and a stage could not be read as a document
CONFLICT_TYPE = "conflict-type"  # a rename or other conflict type than content or modify/delete
NOT_MARKDOWN = "not-markdown"
OUTSIDE_SCAN = "outside-scan"  # outside the handoff's rewrite scan set, or not a regular file

RULES_FIX = f"{DEVKIT} rules fix"


class MergeNotInProgressError(SpecError):
    """``settle-conflicts`` ran where no merge is in progress (``INPUT_ERROR``); nothing changed."""

    code = "SPEC_MERGE_NOT_IN_PROGRESS"
    input_error = True
    fix = "Run the command in the task worktree while its merge of the base branch is stopped on conflicts"


class ConflictsRemainNotice(SpecError):
    """Unmerged paths remain after ``settle-conflicts``; the ``[UNSETTLED]`` lines list them (``NOTICE``)."""

    code = "SPEC_CONFLICTS_REMAIN"
    level = Level.NOTICE
    fix = (
        "Resolve each [UNSETTLED] path by hand and stage it with git add or git rm, then run "
        f"{RULES_FIX} and commit the merge"
    )


@dataclass(frozen=True)
class SettledPath:
    """A conflict settled by keeping one side unchanged: its committed stage (``content``) or its deletion."""

    path: str
    kept: str
    result: str

    def to_dict(self) -> dict[str, object]:
        return {"path": self.path, "kept": self.kept, "result": self.result}


@dataclass(frozen=True)
class UnsettledPath:
    """A conflict left unmerged for the Host, with the reason the command did not settle it."""

    path: str
    reason: str

    def to_dict(self) -> dict[str, object]:
        return {"path": self.path, "reason": self.reason}


@dataclass(frozen=True)
class SettleResult:
    """What ``settle-conflicts`` staged and what it left; ``remaining`` is whether Git still has unmerged paths."""

    settled: list[SettledPath] = field(default_factory=list)
    unsettled: list[UnsettledPath] = field(default_factory=list)
    remaining: bool = False
    notices: list[AdvisoryError] = field(default_factory=list)

    @property
    def next_command(self) -> str | None:
        """``uv run devkit rules fix`` once no unmerged path remains, else ``None``."""
        return None if self.remaining else RULES_FIX

    def to_dict(self) -> dict[str, object]:
        return {
            "settled": [item.to_dict() for item in self.settled],
            "unsettled": [item.to_dict() for item in self.unsettled],
            "next_command": self.next_command,
            "notices": [notice.to_dict() for notice in self.notices],
        }
