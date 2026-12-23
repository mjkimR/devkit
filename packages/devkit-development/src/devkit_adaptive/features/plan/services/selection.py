"""Select what one tier lists from the resolved extensions and the changed paths: matching checks, the tier's roles
and the batch document targets. Pure functions; no Git, file or index access."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence

from devkit_core.base.errors import ArgumentError
from devkit_docs.utils.paths import covers

from devkit_adaptive.features.extensions.models.schema import KERNEL_ROLE_BASES, PROJECT_SOURCE, Check, Extensions
from devkit_adaptive.features.plan.models.plan import (
    BATCH_ROLES,
    BATCH_TIER,
    CONTEXT_RECORD,
    GATE_PREFIX,
    TASK_TIER,
    DocumentTarget,
    Owner,
    PlannedCheck,
    PlannedRole,
)

TIER_FIX = "Pass --tier task, --tier batch or --tier gate:<name> with a gate the extensions declare"


def parse_tier(value: str) -> str:
    """``value`` when it is ``task``, ``batch`` or ``gate:<name>`` with a nonempty name; else ``ArgumentError``."""
    if value in (TASK_TIER, BATCH_TIER) or (value.startswith(GATE_PREFIX) and value.removeprefix(GATE_PREFIX)):
        return value
    raise ArgumentError(f"--tier {value!r}: expected task, batch or gate:<name>", target_files=["--tier"], fix=TIER_FIX)


def require_gate(extensions: Extensions, tier: str) -> None:
    """``ArgumentError`` when ``tier`` names a gate the extensions do not declare."""
    if not tier.startswith(GATE_PREFIX):
        return
    name = tier.removeprefix(GATE_PREFIX)
    if extensions.gate(name) is None:
        declared = ", ".join(gate.name for gate in extensions.gates) or "none"
        raise ArgumentError(
            f"--tier {tier}: no gate {name!r} is declared (declared gates: {declared})",
            target_files=["--tier"],
            fix=TIER_FIX,
        )


def applies(check: Check, changed: Iterable[str]) -> bool:
    """Whether ``check`` applies: it has no ``paths``, or one of its prefixes covers a changed path on whole
    segments."""
    if not check.paths:
        return True
    paths = list(changed)
    return any(covers(prefix, path) for prefix in check.paths for path in paths)


def select_checks(
    extensions: Extensions, tier: str, changed: Sequence[str], env: Mapping[str, str]
) -> tuple[PlannedCheck, ...]:
    """The checks of ``tier`` in merge order that apply to ``changed``, each with ``env``."""
    pairs = tuple(env.items())
    return tuple(PlannedCheck(check, pairs) for check in extensions.checks(tier) if applies(check, changed))


def tier_role_ids(extensions: Extensions, tier: str) -> tuple[str, ...]:
    """``task``: none; ``batch``: ``reviewer`` and ``documenter``; ``gate:<name>``: the gate's roles."""
    if tier == TASK_TIER:
        return ()
    if tier == BATCH_TIER:
        return BATCH_ROLES
    gate = extensions.gate(tier.removeprefix(GATE_PREFIX))
    return gate.roles if gate is not None else ()


def select_roles(extensions: Extensions, tier: str) -> tuple[PlannedRole, ...]:
    """The tier's roles in tier order, each kernel role with the overlays extending it in merge order; a role ID the
    merged extensions no longer hold (disabled) is left out."""
    planned: list[PlannedRole] = []
    for identifier in tier_role_ids(extensions, tier):
        role = extensions.role(identifier)
        if role is None:
            continue
        overlays = extensions.overlays(identifier) if identifier in KERNEL_ROLE_BASES else ()
        planned.append(PlannedRole(role, overlays))
    return tuple(planned)


def project_check_missing(extensions: Extensions) -> bool:
    """Whether no batch check is sourced from the project configuration."""
    return not any(check.source == PROJECT_SOURCE for check in extensions.batch_checks)


def document_targets(
    changed: Sequence[str],
    owners: Mapping[str, Sequence[Owner]],
    ignore: Iterable[str],
    indexed: Iterable[str],
) -> tuple[tuple[DocumentTarget, ...], tuple[str, ...]]:
    """``documents``: each changed path with owners, in ``changed`` order; ``uncovered``: each changed path with no
    owner that no ``docs.ignore`` prefix covers and that is neither an indexed document nor the current-context
    record."""
    prefixes, documents = tuple(ignore), frozenset(indexed)
    targets = tuple(DocumentTarget(path, tuple(owners[path])) for path in changed if owners.get(path))
    uncovered = tuple(
        path
        for path in changed
        if not owners.get(path)
        and not any(covers(prefix, path) for prefix in prefixes)
        and path not in documents
        and path != CONTEXT_RECORD
    )
    return targets, uncovered
