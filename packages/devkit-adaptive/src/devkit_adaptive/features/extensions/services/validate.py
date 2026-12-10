"""Per-source and merged-result validation: referenced documents, role bases, gate roles, ``disable`` and commands."""

from __future__ import annotations

import shutil
from dataclasses import replace
from pathlib import Path

from devkit.advisory import AdvisoryError

from devkit_adaptive.base.errors import CommandUnresolved, ExtensionInvalid
from devkit_adaptive.features.extensions.models.schema import (
    BUNDLE_PREFIX,
    KERNEL_ROLE_BASES,
    Check,
    Contribution,
    Extensions,
    Gate,
    Route,
)
from devkit_adaptive.features.extensions.repositories.sources import LoadedSource, Workspace


def _invalid(loaded: LoadedSource, message: str) -> ExtensionInvalid:
    source = loaded.source
    return ExtensionInvalid(f"{source.name}: {message}", target_files=[source.path] if source.path else None)


class _Locator:
    """Maps the paths one source writes to printed paths and reports each one that maps to no existing file."""

    def __init__(self, workspace: Workspace, loaded: LoadedSource) -> None:
        self.workspace = workspace
        self.loaded = loaded
        self.findings: list[AdvisoryError] = []

    def __call__(self, relative: str, where: str) -> str | None:
        printed = self.loaded.locate(relative)
        if printed is None or not self.workspace.exists(printed):
            origin = "the project" if self.loaded.source.kind == "project" else f"bundle {self.loaded.source.name}"
            self.findings.append(
                _invalid(self.loaded, f"{where}: referenced document {relative} is missing from {origin}")
            )
            return None
        return printed

    def check(self, check: Check, where: str) -> Check | None:
        argv: list[str] = []
        for index, element in enumerate(check.declared_argv):
            if element.startswith(BUNDLE_PREFIX):
                printed = self(element.removeprefix(BUNDLE_PREFIX), f"{where} ({check.id}).argv[{index}]")
                if printed is None:
                    return None
                argv.append(printed)
            else:
                argv.append(element)
        return replace(check, argv=tuple(argv))

    def checks(self, checks: tuple[Check, ...], where: str) -> tuple[Check, ...]:
        return tuple(found for check in checks if (found := self.check(check, where)) is not None)


def locate(
    workspace: Workspace, loaded: LoadedSource, contribution: Contribution
) -> tuple[Contribution, list[AdvisoryError]]:
    """``contribution`` with every role file, ``entry.read`` and route document and ``bundle:`` argv element mapped to
    its printed path; an entry whose path maps to no existing file is dropped and reported."""
    find = _Locator(workspace, loaded)
    roles = []
    for role in contribution.roles:
        if role.file is None:
            roles.append(role)
        elif (file := find(role.file, f"roles ({role.id}).file")) is not None:
            roles.append(replace(role, file=file))
    gates = tuple(
        Gate(gate.name, gate.source, gate.description, gate.roles, find.checks(gate.checks, f"gates.{gate.name}"))
        for gate in contribution.gates
    )
    routes: list[Route] = []
    for route in contribution.routes:
        if route.read is None:
            routes.append(route)
        elif (read := find(route.read, f"entry.routes ({route.when}).read")) is not None:
            routes.append(replace(route, read=read))
    entry_read = tuple(printed for path in contribution.entry_read if (printed := find(path, "entry.read")) is not None)
    mapped = replace(
        contribution,
        roles=tuple(roles),
        task_checks=find.checks(contribution.task_checks, "checks.task"),
        batch_checks=find.checks(contribution.batch_checks, "checks.batch"),
        gates=gates,
        routes=tuple(routes),
        entry_read=entry_read,
    )
    return mapped, find.findings


def subagents(loaded: LoadedSource, contribution: Contribution) -> list[AdvisoryError]:
    """A domain role whose ``subagent`` is not a subagent asset its own bundle ships."""
    return [
        _invalid(
            loaded,
            f"roles ({role.id}).subagent: {role.subagent} is not a subagent asset of bundle {loaded.source.name}",
        )
        for role in contribution.roles
        if role.extends is None and role.subagent not in loaded.subagents
    ]


def references(extensions: Extensions, disable: tuple[str, ...], project: LoadedSource | None) -> list[AdvisoryError]:
    """Gate roles that name no role, and ``disable`` IDs that name no entry or a kernel role."""
    findings: list[AdvisoryError] = []
    roles = {role.id for role in extensions.roles}
    for gate in extensions.gates:
        for role in gate.roles:
            if role not in roles:
                findings.append(
                    ExtensionInvalid(
                        f"{gate.source}: gates.{gate.name}.roles: {role} names no role",
                        target_files=_paths(extensions, gate.source),
                    )
                )
    if project is None:
        return findings
    entries = roles | {check.id for check in extensions.all_checks()} | {gate.name for gate in extensions.gates}
    for identifier in disable:
        if identifier in KERNEL_ROLE_BASES:
            findings.append(_invalid(project, f"disable: {identifier} is a kernel role, which cannot be disabled"))
        elif identifier not in entries:
            findings.append(_invalid(project, f"disable: {identifier} names no role, check or gate"))
    return findings


def _paths(extensions: Extensions, source: str) -> list[str] | None:
    paths = [item.path for item in extensions.sources if item.name == source and item.path]
    return paths or None


def apply_disable(extensions: Extensions, disable: tuple[str, ...]) -> Extensions:
    """``extensions`` without the roles, checks and gates ``disable`` names (kernel roles are kept), and without the
    disabled roles in gate role lists."""
    if not disable:
        return extensions
    off = set(disable) - set(KERNEL_ROLE_BASES)
    gates = tuple(
        Gate(
            gate.name,
            gate.source,
            gate.description,
            tuple(role for role in gate.roles if role not in off),
            tuple(check for check in gate.checks if check.id not in off),
        )
        for gate in extensions.gates
        if gate.name not in off
    )
    return replace(
        extensions,
        roles=tuple(role for role in extensions.roles if role.id not in off),
        task_checks=tuple(check for check in extensions.task_checks if check.id not in off),
        batch_checks=tuple(check for check in extensions.batch_checks if check.id not in off),
        gates=gates,
        disabled=tuple(dict.fromkeys(disable)),
    )


def unresolved_commands(extensions: Extensions, base: Path) -> list[AdvisoryError]:
    """Each check whose ``argv[0]`` does not resolve here: a mapped ``bundle:`` path must be an existing file, a path
    with a separator must be an executable relative to ``base``, and a bare name must be on ``PATH``."""
    findings: list[AdvisoryError] = []
    for check in extensions.all_checks():
        command = check.argv[0]
        if check.declared_argv[0].startswith(BUNDLE_PREFIX):
            resolved = (base / command).is_file()
        elif "/" in command:
            resolved = shutil.which(str(base / command)) is not None
        else:
            resolved = shutil.which(command) is not None
        if not resolved:
            findings.append(
                CommandUnresolved(
                    f"{check.source}: check {check.id} ({check.tier}): command {command} does not resolve",
                    target_files=_paths(extensions, check.source),
                )
            )
    return findings
