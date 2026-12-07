"""The subagent role vocabulary: which contract defines a stage role and, for a role file, which subagent carries it."""

from __future__ import annotations

from dataclasses import dataclass, field

from devkit_agt.features.workflow.models.errors import WorkflowError


@dataclass(frozen=True)
class RoleContract:
    """Where a role is defined.

    ``path`` is the workspace-relative contract: a subagent contract (or its first projected file) or a role file.
    ``subagent`` names the subagent that carries a role file; ``None`` for a role spawned under its own name.
    """

    path: str
    subagent: str | None = None


@dataclass(frozen=True)
class RoleVocabulary:
    """Every role a stage may name, and the role-file problems ``validate`` reports."""

    roles: dict[str, RoleContract] = field(default_factory=dict)
    problems: tuple[WorkflowError, ...] = ()
