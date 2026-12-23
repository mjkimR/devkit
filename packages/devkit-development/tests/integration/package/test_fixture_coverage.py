"""AC-19: the fixture domain bundle and the installed-consumer e2e test exercise every schema 1 field and command.

The field set comes from the extension parser's key tables in `devkit_adaptive.features.extensions.models.schema`;
the fields used are those of the fixture extension plus the project table the e2e test appends (its literal
`PROJECT_EXTENSION`). The command registry is the `devkit adaptive` click group; the commands exercised are the
leading literal arguments of every `adaptive(...)` call in the e2e module, read with `ast` (so a call that is written
but never reached still counts: the e2e test runs straight through, with no branches).
"""

from __future__ import annotations

import ast
import tomllib
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import click

from devkit_adaptive.cli import cli
from devkit_adaptive.features.extensions.models import schema
from devkit_adaptive.features.plan.models.plan import BATCH_TIER, GATE_PREFIX, TASK_TIER

PACKAGE = Path(__file__).resolve().parents[3]
FIXTURE_EXTENSION = PACKAGE / "tests/support/fixture_domain/src/fixture_domain/bundle" / schema.EXTENSION_PATH
E2E = PACKAGE / "tests/e2e/bundles/adaptive_dev/test_installed_consumer.py"
# The entry tables the parser knows; a new one needs a matching walk in `used_fields`.
ENTRY_KEY_TABLES = {"_ROLE_KEYS", "_CHECK_KEYS", "_GATE_KEYS", "_ROUTE_KEYS"}


def schema_fields() -> set[str]:
    """Every schema 1 field: top-level keys, section keys and the keys of role, check, gate and route entries (a check
    entry is one shape in `checks.task`, `checks.batch` and `gates.<name>.checks`)."""
    fields: set[str] = set(schema._PROJECT_ONLY)
    for section, keys in schema._SECTIONS.items():
        fields.add(section)
        fields.update(f"{section}.{key}" for key in keys or ())
    fields.update(f"roles[].{key}" for key in schema._ROLE_KEYS)
    fields.update(f"check.{key}" for key in schema._CHECK_KEYS)
    fields.update(f"gates.*.{key}" for key in schema._GATE_KEYS)
    fields.update(f"entry.routes[].{key}" for key in schema._ROUTE_KEYS)
    return fields


def used_fields(data: Mapping[str, Any]) -> set[str]:
    """The fields one extension source sets, named as `schema_fields` names them."""
    used: set[str] = set()

    def checks(entries: list[dict[str, Any]]) -> None:
        for entry in entries:
            used.update(f"check.{key}" for key in entry)

    for section, value in data.items():
        used.add(section)
        if section == "roles":
            for role in value:
                used.update(f"roles[].{key}" for key in role)
        elif section == "gates":
            for gate in value.values():
                used.update(f"gates.*.{key}" for key in gate)
                checks(gate.get("checks", []))
        elif isinstance(value, dict):
            for key, item in value.items():
                used.add(f"{section}.{key}")
                if section == "checks":
                    checks(item)
                elif (section, key) == ("entry", "routes"):
                    for route in item:
                        used.update(f"entry.routes[].{field}" for field in route)
    return used


def _e2e_tree() -> ast.Module:
    return ast.parse(E2E.read_text())


def project_extension() -> dict[str, Any]:
    """The `[tool.devkit-adaptive]` table of the e2e module's literal `PROJECT_EXTENSION`."""
    for node in _e2e_tree().body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "PROJECT_EXTENSION" for target in node.targets
        ):
            return tomllib.loads(ast.literal_eval(node.value))["tool"][schema.PROJECT_TABLE]
    raise AssertionError(f"{E2E} defines no literal PROJECT_EXTENSION")


def registry(group: click.Group = cli, prefix: tuple[str, ...] = ()) -> set[tuple[str, ...]]:
    """Every leaf command path of the `devkit adaptive` group."""
    leaves: set[tuple[str, ...]] = set()
    for name, command in group.commands.items():
        if isinstance(command, click.Group):
            leaves |= registry(command, (*prefix, name))
        else:
            leaves.add((*prefix, name))
    return leaves


def adaptive_calls() -> Iterator[list[str]]:
    """The literal string arguments of each `adaptive(...)` or `<object>.adaptive(...)` call in the e2e module."""
    for node in ast.walk(_e2e_tree()):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else None
        if name != "adaptive":
            continue
        yield [arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else "" for arg in node.args]


def command_path(args: list[str]) -> tuple[str, ...]:
    """The registry path the leading arguments name; fails on an argument naming no command."""
    path: list[str] = []
    command: click.Command = cli
    for arg in args:
        if not isinstance(command, click.Group):
            break
        assert arg in command.commands, (
            f"adaptive{tuple(args)}: {arg!r} is not a command of {' '.join(path) or 'adaptive'}"
        )
        command = command.commands[arg]
        path.append(arg)
    assert not isinstance(command, click.Group), f"adaptive{tuple(args)} names a group, not a command"
    return tuple(path)


def test_parser_entry_tables_are_known():
    tables = {name for name, value in vars(schema).items() if name.endswith("_KEYS") and isinstance(value, frozenset)}
    assert tables == ENTRY_KEY_TABLES, "a new entry table needs its walk in used_fields"


def test_every_schema_field_is_used_by_the_fixture_or_the_e2e_project_table():
    fixture = tomllib.loads(FIXTURE_EXTENSION.read_text())
    used = used_fields(fixture) | used_fields(project_extension())
    fields = schema_fields()
    assert used <= fields, f"fields outside schema 1: {sorted(used - fields)}"
    assert fields - used == set(), f"schema 1 fields no fixture source uses: {sorted(fields - used)}"


def test_detector_reports_an_unused_field():
    assert "check.timeout" in schema_fields() - used_fields({"checks": {"task": [{"id": "a", "argv": ["true"]}]}})


def test_every_command_is_invoked_by_the_e2e_test():
    calls = list(adaptive_calls())
    invoked = {command_path(args) for args in calls}
    assert registry() - invoked == set(), f"commands the e2e test never runs: {sorted(registry() - invoked)}"
    tiers = {args[args.index("--tier") + 1] for args in calls if "--tier" in args}
    assert {TASK_TIER, BATCH_TIER} <= tiers
    assert any(tier.startswith(GATE_PREFIX) for tier in tiers)
