"""Adaptive extension schemas 1 and 2: the kernel role constant, the resolved model and the parser of one source.

A source is one selected bundle's ``adaptive/extension.toml`` or the project's ``[tool.devkit-adaptive]`` table of
``.devkit/config.toml``. ``parse`` reads one source's data into a ``Contribution`` whose paths are still as written
(bundle-source-relative, or project-relative for the project) and returns every ``ADAPTIVE_EXTENSION_INVALID``
finding of that source; mapping, merging and cross-source validation belong to the services.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import UnsafePathError
from devkit_core.core.paths import normalize_relpath

from devkit_adaptive.base.errors import ExtensionInvalid
from devkit_adaptive.utils import patterns

SCHEMA = 1
# Schema 2 is schema 1 plus pattern entries in ``boundary.hub_only`` (CAP-DLV-adaptive-kernel ``glob-scope``), so a
# kernel that reads only schema 1 refuses such a source by its version instead of by a pattern it cannot read.
PATTERN_SCHEMA = 2
SCHEMAS = (SCHEMA, PATTERN_SCHEMA)
KERNEL_SOURCE = "kernel"
PROJECT_SOURCE = "project"
KERNEL_BUNDLE = "development"
EXTENSION_PATH = "adaptive/extension.toml"
PROJECT_CONFIG = ".devkit/config.toml"
PROJECT_TABLE = "devkit-adaptive"
BUNDLE_PREFIX = "bundle:"
DEFAULT_TIMEOUT = 600
TIERS = ("task", "batch")
ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
GLOB_CHARACTERS = patterns.GLOB_CHARACTERS

# Kernel role ID -> the generic subagent that carries it; the role file is adaptive/roles/<id>.md of the development bundle.
KERNEL_ROLES: tuple[tuple[str, str], ...] = (
    ("planner", "role-worker"),
    ("implementer", "implementer"),
    ("reviewer", "reviewer"),
    ("documenter", "implementer"),
    ("clarifier", "role-worker"),
    ("lead", "role-worker"),
)
KERNEL_ROLE_BASES: Mapping[str, str] = dict(KERNEL_ROLES)


def kernel_role_file(role: str) -> str:
    """The kernel role file of ``role``, relative to the development bundle source."""
    return f"adaptive/roles/{role}.md"


@dataclass(frozen=True)
class Source:
    """One extension source: ``kind`` is ``kernel``, ``bundle`` or ``project``; ``path`` is the file it was read from,
    as printed (project-relative, or under the ``--bundle`` directory); ``None`` for the kernel."""

    name: str
    kind: str
    path: str | None

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "kind": self.kind, "path": self.path}


@dataclass(frozen=True)
class Role:
    """A role the Host can assign.

    - kernel role: ``extends`` is ``None``, ``subagent`` its generic base, ``file`` the kernel role file;
    - overlay: ``extends`` names the kernel role it narrows, ``subagent`` is that kernel role's base and ``file`` the
      overlay role file the child reads after the kernel role file;
    - domain role: ``extends`` is ``None``, ``subagent`` the bundle's own subagent asset, ``file`` optional.
    """

    id: str
    source: str
    subagent: str | None
    extends: str | None = None
    file: str | None = None
    description: str | None = None

    @property
    def base(self) -> str | None:
        """The subagent that carries the role (for an overlay, the extended kernel role's base)."""
        if self.extends is not None:
            return KERNEL_ROLE_BASES.get(self.extends)
        return self.subagent

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "source": self.source,
            "base": self.base,
            "extends": self.extends,
            "file": self.file,
            "description": self.description,
        }


@dataclass(frozen=True)
class Check:
    """A command check. ``tier`` is ``task``, ``batch`` or ``gate:<name>``; ``argv`` is the command with every
    ``bundle:`` element mapped to its printed path, ``declared_argv`` as the source wrote it; ``paths`` are normalized
    literal whole-segment prefixes (empty: the check applies to every change); ``timeout`` is in seconds."""

    id: str
    source: str
    tier: str
    argv: tuple[str, ...]
    paths: tuple[str, ...] = ()
    timeout: int = DEFAULT_TIMEOUT
    declared_argv: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "source": self.source,
            "tier": self.tier,
            "argv": list(self.argv),
            "paths": list(self.paths),
            "timeout": self.timeout,
        }


@dataclass(frozen=True)
class Gate:
    """A named on-demand gate: review ``roles`` (role IDs) and ``checks`` (tier ``gate:<name>``)."""

    name: str
    source: str
    description: str | None = None
    roles: tuple[str, ...] = ()
    checks: tuple[Check, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "source": self.source,
            "description": self.description,
            "roles": list(self.roles),
            "checks": [check.to_dict() for check in self.checks],
        }


@dataclass(frozen=True)
class Route:
    """An ``entry.routes`` entry: when the work meets ``when``, read the document ``read`` or follow ``skill``."""

    when: str
    source: str
    read: str | None = None
    skill: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {"when": self.when, "source": self.source, "read": self.read, "skill": self.skill}


@dataclass(frozen=True)
class Contribution:
    """What one source declares, in file order; ``disable`` is read from the project only."""

    roles: tuple[Role, ...] = ()
    task_checks: tuple[Check, ...] = ()
    batch_checks: tuple[Check, ...] = ()
    gates: tuple[Gate, ...] = ()
    hub_only: tuple[str, ...] = ()
    docs_ignore: tuple[str, ...] = ()
    entry_read: tuple[str, ...] = ()
    routes: tuple[Route, ...] = ()
    headings: tuple[str, ...] = ()
    disable: tuple[str, ...] = ()


@dataclass(frozen=True)
class Extensions:
    """The merged extensions: kernel roles first, then each bundle by name in file order, then the project, with the
    project's ``disable`` applied (``disabled`` lists those IDs). Every path is printed project-relative through the
    installation receipt, or under the ``--bundle`` directory; ``docs_ignore`` holds normalized project-relative
    prefixes and ``hub_only`` such prefixes or project-relative patterns (CAP-DLV-adaptive-kernel ``glob-scope``); ``headings`` follow the kernel's current-context headings."""

    roles: tuple[Role, ...]
    task_checks: tuple[Check, ...] = ()
    batch_checks: tuple[Check, ...] = ()
    gates: tuple[Gate, ...] = ()
    hub_only: tuple[str, ...] = ()
    docs_ignore: tuple[str, ...] = ()
    entry_read: tuple[str, ...] = ()
    routes: tuple[Route, ...] = ()
    headings: tuple[str, ...] = ()
    sources: tuple[Source, ...] = ()
    disabled: tuple[str, ...] = field(default=())

    def role(self, identifier: str) -> Role | None:
        return next((role for role in self.roles if role.id == identifier), None)

    def overlays(self, kernel_role: str) -> tuple[Role, ...]:
        """The overlays extending ``kernel_role``, in merge order."""
        return tuple(role for role in self.roles if role.extends == kernel_role)

    def checks(self, tier: str) -> tuple[Check, ...]:
        """The checks of ``task``, ``batch`` or ``gate:<name>`` in merge order; ``()`` for an undeclared gate."""
        if tier == "task":
            return self.task_checks
        if tier == "batch":
            return self.batch_checks
        gate = self.gate(tier.removeprefix("gate:")) if tier.startswith("gate:") else None
        return gate.checks if gate is not None else ()

    def gate(self, name: str) -> Gate | None:
        return next((gate for gate in self.gates if gate.name == name), None)

    def all_checks(self) -> tuple[Check, ...]:
        return (*self.task_checks, *self.batch_checks, *(check for gate in self.gates for check in gate.checks))

    def to_dict(self) -> dict[str, Any]:
        return {
            "sources": [source.to_dict() for source in self.sources],
            "roles": [role.to_dict() for role in self.roles],
            "checks": {
                "task": [check.to_dict() for check in self.task_checks],
                "batch": [check.to_dict() for check in self.batch_checks],
            },
            "gates": [gate.to_dict() for gate in self.gates],
            "boundary": {"hub_only": list(self.hub_only)},
            "docs": {"ignore": list(self.docs_ignore)},
            "entry": {"read": list(self.entry_read), "routes": [route.to_dict() for route in self.routes]},
            "current_context": {"headings": list(self.headings)},
            "disabled": list(self.disabled),
        }


@dataclass(frozen=True)
class Resolution:
    """The outcome of reading every source: ``extensions`` is ``None`` when a conflict prevents a merged result;
    ``findings`` holds every invalid item, conflict and (when asked) unresolved command, in source order."""

    sources: tuple[Source, ...]
    extensions: Extensions | None
    findings: tuple[AdvisoryError, ...] = ()

    @property
    def valid(self) -> bool:
        return self.extensions is not None and not self.findings


def kernel_roles(files: Mapping[str, str]) -> tuple[Role, ...]:
    """The six kernel roles with their printed role files (``files``: role ID -> path)."""
    return tuple(Role(id=role, source=KERNEL_SOURCE, subagent=base, file=files[role]) for role, base in KERNEL_ROLES)


# Parsing one source.

_SECTIONS: dict[str, frozenset[str] | None] = {
    "schema": None,
    "roles": None,
    "checks": frozenset(TIERS),
    "gates": None,
    "boundary": frozenset({"hub_only"}),
    "docs": frozenset({"ignore"}),
    "entry": frozenset({"read", "routes"}),
    "current_context": frozenset({"headings"}),
}
_PROJECT_ONLY = frozenset({"disable"})
_ROLE_KEYS = frozenset({"id", "subagent", "extends", "file", "description"})
_CHECK_KEYS = frozenset({"id", "argv", "paths", "timeout"})
_GATE_KEYS = frozenset({"description", "roles", "checks"})
_ROUTE_KEYS = frozenset({"when", "read", "skill"})


class _Parser:
    def __init__(self, source: Source) -> None:
        self.source = source
        self.project = source.kind == "project"
        self.findings: list[AdvisoryError] = []
        # The project table has no schema; it is read only by the project's own kernel, so it may hold patterns.
        self.patterns = self.project

    def bad(self, where: str, problem: str) -> None:
        self.findings.append(
            ExtensionInvalid(
                f"{self.source.name}: {where}: {problem}",
                target_files=[self.source.path] if self.source.path else None,
            )
        )

    def table(self, value: Any, where: str, keys: frozenset[str]) -> dict[str, Any] | None:
        if not isinstance(value, dict):
            self.bad(where, "expected a table")
            return None
        unknown = sorted(set(value) - keys)
        if unknown:
            self.bad(where, f"unknown keys {', '.join(unknown)} (allowed: {', '.join(sorted(keys))})")
        return value

    def tables(self, value: Any, where: str) -> list[tuple[str, Any]]:
        if not isinstance(value, list):
            self.bad(where, "expected an array of tables")
            return []
        return [(f"{where}[{index}]", item) for index, item in enumerate(value)]

    def text(self, value: Any, where: str, *, required: bool = True) -> str | None:
        if value is None and not required:
            return None
        if not isinstance(value, str) or not value.strip() or "\n" in value:
            self.bad(where, "expected a nonempty one-line string")
            return None
        return value

    def identifier(self, value: Any, where: str) -> str | None:
        if not isinstance(value, str) or not ID_PATTERN.fullmatch(value):
            self.bad(where, f"ID {value!r} must match [a-z0-9][a-z0-9-]{{0,39}}")
            return None
        return value

    def strings(self, value: Any, where: str) -> list[str]:
        if not isinstance(value, list) or not value or not all(isinstance(item, str) and item for item in value):
            self.bad(where, "expected a nonempty array of nonempty strings")
            return []
        return list(value)

    def path(self, value: Any, where: str) -> str | None:
        """A document path, relative to the bundle source (or the project), in canonical form."""
        if not isinstance(value, str):
            self.bad(where, "expected a path string")
            return None
        if value.startswith(BUNDLE_PREFIX):
            self.bad(where, f"{value}: document paths are written without {BUNDLE_PREFIX}")
            return None
        try:
            normalize_relpath(value, canonical=True)
        except UnsafePathError as exc:
            self.bad(where, f"{exc}")
            return None
        return value

    def prefix(self, value: str, where: str) -> str | None:
        """A literal whole-segment prefix, normalized: ``.`` or a canonical relative path without a trailing ``/``."""
        if any(char in value for char in GLOB_CHARACTERS):
            self.bad(where, f"{value}: prefixes are literal paths; glob characters {GLOB_CHARACTERS} are not allowed")
            return None
        if value in {".", "./"}:
            return "."
        trimmed = value[:-1] if value.endswith("/") else value
        try:
            return str(normalize_relpath(trimmed, canonical=True))
        except UnsafePathError as exc:
            self.bad(where, f"{exc}")
            return None

    def pattern(self, value: str, where: str) -> str | None:
        """A literal prefix normalized as ``prefix`` does, or a valid pattern without its trailing ``/``."""
        if not patterns.is_pattern(value):
            return self.prefix(value, where)
        if not self.patterns:
            self.bad(
                where, f"{value}: a pattern needs schema = {PATTERN_SCHEMA}; schema {SCHEMA} takes literal prefixes"
            )
            return None
        try:
            return patterns.validate(value)
        except ValueError as exc:
            self.bad(where, f"{value}: {exc}")
            return None

    def prefixes(self, value: Any, where: str, *, globs: bool = False) -> tuple[str, ...]:
        """Normalized entries without duplicates; ``globs`` also accepts patterns."""
        result: list[str] = []
        entry = self.pattern if globs else self.prefix
        for index, item in enumerate(self.strings(value, where)):
            normalized = entry(item, f"{where}[{index}]")
            if normalized is not None and normalized not in result:
                result.append(normalized)
        return tuple(result)

    def role(self, value: Any, where: str) -> Role | None:
        data = self.table(value, where, _ROLE_KEYS)
        if data is None:
            return None
        identifier = self.identifier(data.get("id"), f"{where}.id")
        where = f"{where} ({data.get('id')})" if identifier else where
        description = self.text(data.get("description"), f"{where}.description", required=False)
        subagent, extends = data.get("subagent"), data.get("extends")
        file = self.path(data["file"], f"{where}.file") if "file" in data else None
        if subagent is not None and extends is not None:
            self.bad(where, "a role declares either subagent (domain role) or extends (overlay), not both")
            return None
        if extends is not None:
            if extends not in KERNEL_ROLE_BASES:
                self.bad(
                    f"{where}.extends",
                    f"{extends!r} is not a kernel role ({', '.join(KERNEL_ROLE_BASES)})",
                )
                return None
            if "file" not in data:
                self.bad(where, "an overlay needs file, the role file read after the kernel role file")
                return None
        elif self.project:
            self.bad(where, "a project role extends a kernel role (extends and file); subagent is for bundle roles")
            return None
        elif subagent is None:
            self.bad(where, "a role declares subagent (domain role) or extends (overlay)")
            return None
        elif self.identifier(subagent, f"{where}.subagent") is None:
            return None
        if identifier is None or ("file" in data and file is None):
            return None
        return Role(
            id=identifier,
            source=self.source.name,
            subagent=subagent if extends is None else KERNEL_ROLE_BASES[extends],
            extends=extends,
            file=file,
            description=description,
        )

    def check(self, value: Any, where: str, tier: str) -> Check | None:
        data = self.table(value, where, _CHECK_KEYS)
        if data is None:
            return None
        valid = not (set(data) - _CHECK_KEYS)
        identifier = self.identifier(data.get("id"), f"{where}.id")
        where = f"{where} ({data.get('id')})" if identifier else where
        argv: list[str] = []
        if "argv" not in data:
            self.bad(where, "argv is required: a check is a command, a nonempty array of strings")
        else:
            argv = self.strings(data["argv"], f"{where}.argv")
        for index, element in enumerate(argv):
            if not element.startswith(BUNDLE_PREFIX):
                continue
            if self.project:
                self.bad(f"{where}.argv[{index}]", f"{element}: project checks use project-relative paths, not bundle:")
                valid = False
            elif self.path(element.removeprefix(BUNDLE_PREFIX), f"{where}.argv[{index}]") is None:
                valid = False
        paths: tuple[str, ...] = ()
        if "paths" in data:
            count = len(self.findings)
            paths = self.prefixes(data["paths"], f"{where}.paths")
            valid = valid and len(self.findings) == count
        timeout = data.get("timeout", DEFAULT_TIMEOUT)
        if isinstance(timeout, bool) or not isinstance(timeout, int) or timeout <= 0:
            self.bad(f"{where}.timeout", "expected a positive integer number of seconds")
            valid = False
        if not valid or identifier is None or not argv:
            return None
        return Check(
            id=identifier,
            source=self.source.name,
            tier=tier,
            argv=tuple(argv),
            paths=paths,
            timeout=timeout,
            declared_argv=tuple(argv),
        )

    def checks(self, value: Any, where: str, tier: str) -> tuple[Check, ...]:
        found = (self.check(item, item_where, tier) for item_where, item in self.tables(value, where))
        return tuple(check for check in found if check is not None)

    def gate(self, name: str, value: Any) -> Gate | None:
        where = f"gates.{name}"
        data = self.table(value, where, _GATE_KEYS)
        identifier = self.identifier(name, where)
        if data is None:
            return None
        description = self.text(data.get("description"), f"{where}.description", required=False)
        roles: list[str] = []
        if "roles" in data:
            roles = [
                role
                for index, item in enumerate(self.strings(data["roles"], f"{where}.roles"))
                if (role := self.identifier(item, f"{where}.roles[{index}]")) is not None
            ]
        checks = self.checks(data.get("checks", []), f"{where}.checks", f"gate:{name}")
        if identifier is None:
            return None
        return Gate(name=name, source=self.source.name, description=description, roles=tuple(roles), checks=checks)

    def route(self, value: Any, where: str) -> Route | None:
        data = self.table(value, where, _ROUTE_KEYS)
        if data is None:
            return None
        when = self.text(data.get("when"), f"{where}.when")
        if ("read" in data) == ("skill" in data):
            self.bad(where, "a route declares exactly one of read (a document) or skill (a skill name)")
            return None
        read = self.path(data["read"], f"{where}.read") if "read" in data else None
        skill = self.text(data["skill"], f"{where}.skill") if "skill" in data else None
        if when is None or (read is None and skill is None):
            return None
        return Route(when=when, source=self.source.name, read=read, skill=skill)

    def parse(self, data: Mapping[str, Any]) -> Contribution:
        allowed = set(_SECTIONS) - {"schema"} | _PROJECT_ONLY if self.project else set(_SECTIONS)
        unknown = sorted(set(data) - allowed)
        if unknown:
            self.bad("top level", f"unknown keys {', '.join(unknown)} (allowed: {', '.join(sorted(allowed))})")
        if not self.project:
            schema = data.get("schema")
            if "schema" not in data:
                self.bad("schema", f"schema is required; this kernel reads schema {SCHEMA} or {PATTERN_SCHEMA}")
                return Contribution()
            if isinstance(schema, bool) or schema not in SCHEMAS:
                self.bad("schema", f"unknown schema {schema!r}; this kernel reads schema {SCHEMA} or {PATTERN_SCHEMA}")
                return Contribution()
            self.patterns = schema == PATTERN_SCHEMA
        sections = {
            key: self.table(data[key], key, keys) or {}
            for key, keys in _SECTIONS.items()
            if keys is not None and key in data
        }
        roles = tuple(
            role for where, item in self.tables(data.get("roles", []), "roles") if (role := self.role(item, where))
        )
        checks = sections.get("checks", {})
        task_checks = self.checks(checks.get("task", []), "checks.task", "task")
        batch_checks = self.checks(checks.get("batch", []), "checks.batch", "batch")
        gates_table = data.get("gates", {})
        gates: list[Gate] = []
        if not isinstance(gates_table, dict):
            self.bad("gates", "expected a table of gates")
        else:
            gates = [gate for name, value in gates_table.items() if (gate := self.gate(name, value)) is not None]
        boundary, docs = sections.get("boundary", {}), sections.get("docs", {})
        hub_only = (
            self.prefixes(boundary["hub_only"], "boundary.hub_only", globs=True) if "hub_only" in boundary else ()
        )
        docs_ignore = self.prefixes(docs["ignore"], "docs.ignore") if "ignore" in docs else ()
        entry = sections.get("entry", {})
        read = tuple(
            path
            for index, item in enumerate(self.strings(entry["read"], "entry.read") if "read" in entry else [])
            if (path := self.path(item, f"entry.read[{index}]")) is not None
        )
        routes = tuple(
            route
            for where, item in self.tables(entry.get("routes", []), "entry.routes")
            if (route := self.route(item, where)) is not None
        )
        context = sections.get("current_context", {})
        headings = tuple(
            heading
            for index, item in enumerate(
                self.strings(context["headings"], "current_context.headings") if "headings" in context else []
            )
            if (heading := self.text(item, f"current_context.headings[{index}]")) is not None
        )
        disable: list[str] = []
        if self.project and "disable" in data:
            disable = [
                value
                for index, item in enumerate(self.strings(data["disable"], "disable"))
                if (value := self.identifier(item, f"disable[{index}]")) is not None
            ]
        return Contribution(
            roles=roles,
            task_checks=task_checks,
            batch_checks=batch_checks,
            gates=tuple(gates),
            hub_only=hub_only,
            docs_ignore=docs_ignore,
            entry_read=read,
            routes=routes,
            headings=headings,
            disable=tuple(disable),
        )


def parse(data: Mapping[str, Any], source: Source) -> tuple[Contribution, list[AdvisoryError]]:
    """Read one source's schema 1 or 2 data; return what it declares (paths as written) and every invalid item.

    A bundle source must declare ``schema = 1`` or ``schema = 2`` (any other value stops reading that source), and only
    schema 2 accepts a pattern in ``boundary.hub_only``; the project table takes
    the same keys except ``schema``, accepts only overlay roles and no ``bundle:`` element, and adds ``disable``.
    """
    parser = _Parser(source)
    contribution = parser.parse(data)
    return contribution, parser.findings
