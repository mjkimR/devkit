"""Merge the sources in order and collect every conflict between them."""

from __future__ import annotations

from collections.abc import Sequence

from devkit.advisory import AdvisoryError

from devkit_adaptive.base.errors import ExtensionConflict
from devkit_adaptive.features.extensions.models.schema import (
    Check,
    Contribution,
    Extensions,
    Gate,
    Role,
    Route,
    Source,
)


def _condition(when: str) -> str:
    """The route condition two sources may not share: whitespace-collapsed and case-folded."""
    return " ".join(when.split()).casefold()


class _Claims:
    """First claim of each key per namespace; a second claim is a conflict naming both sources."""

    def __init__(self, sources: dict[str, Source]) -> None:
        self.sources = sources
        self.owners: dict[tuple[str, str], str] = {}
        self.findings: list[AdvisoryError] = []

    def claim(self, namespace: str, key: str, label: str, source: str) -> bool:
        """Record ``source`` as the owner of ``key``; ``False`` and a conflict when another entry owns it."""
        first = self.owners.get((namespace, key))
        if first is None:
            self.owners[(namespace, key)] = source
            return True
        names = f"twice by {source}" if first == source else f"by {first} and {source}"
        targets = [path for name in dict.fromkeys((first, source)) if (path := self._path(name))]
        self.findings.append(ExtensionConflict(f"{label} is defined {names}", target_files=targets or None))
        return False

    def _path(self, name: str) -> str | None:
        source = self.sources.get(name)
        return source.path if source is not None else None


def merge(
    kernel: Sequence[Role], contributions: Sequence[tuple[Source, Contribution]]
) -> tuple[Extensions | None, list[AdvisoryError]]:
    """Merge the kernel roles and ``contributions`` (bundles by name, then the project) in order.

    A role ID defined twice (a kernel role ID included), a check ID twice in one tier or one gate, a gate name twice or
    a route condition twice is an ``ADAPTIVE_EXTENSION_CONFLICT`` naming both sources; with any conflict the result is
    ``None``. ``hub_only``, ``docs_ignore``, ``entry_read`` and ``headings`` keep their first occurrence. ``disable``
    is not applied here.
    """
    sources = {source.name: source for source, _ in contributions}
    claims = _Claims(sources)
    roles: list[Role] = []
    for role in kernel:
        claims.claim("role", role.id, f"role {role.id}", role.source)
        roles.append(role)
    tiers: dict[str, list[Check]] = {"task": [], "batch": []}
    gates: list[Gate] = []
    routes: list[Route] = []
    lists: dict[str, list[str]] = {"hub_only": [], "docs_ignore": [], "entry_read": [], "headings": []}
    for source, contribution in contributions:
        for role in contribution.roles:
            if claims.claim("role", role.id, f"role {role.id}", source.name):
                roles.append(role)
        for tier, checks in (("task", contribution.task_checks), ("batch", contribution.batch_checks)):
            for check in checks:
                if claims.claim(f"check:{tier}", check.id, f"{tier} check {check.id}", source.name):
                    tiers[tier].append(check)
        for gate in contribution.gates:
            if not claims.claim("gate", gate.name, f"gate {gate.name}", source.name):
                continue
            kept = tuple(
                check
                for check in gate.checks
                if claims.claim(f"check:gate:{gate.name}", check.id, f"gate {gate.name} check {check.id}", source.name)
            )
            gates.append(Gate(gate.name, gate.source, gate.description, gate.roles, kept))
        for route in contribution.routes:
            if claims.claim("route", _condition(route.when), f"route condition {route.when!r}", source.name):
                routes.append(route)
        for key, values in (
            ("hub_only", contribution.hub_only),
            ("docs_ignore", contribution.docs_ignore),
            ("entry_read", contribution.entry_read),
            ("headings", contribution.headings),
        ):
            lists[key].extend(value for value in values if value not in lists[key])
    if claims.findings:
        return None, claims.findings
    return (
        Extensions(
            roles=tuple(roles),
            task_checks=tuple(tiers["task"]),
            batch_checks=tuple(tiers["batch"]),
            gates=tuple(gates),
            hub_only=tuple(lists["hub_only"]),
            docs_ignore=tuple(lists["docs_ignore"]),
            entry_read=tuple(lists["entry_read"]),
            routes=tuple(routes),
            headings=tuple(lists["headings"]),
            sources=tuple(source for source, _ in contributions),
        ),
        [],
    )
