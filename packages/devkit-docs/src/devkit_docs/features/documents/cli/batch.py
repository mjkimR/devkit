"""The ordered request and response envelope shared by the two document lookups."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from copy import copy
from typing import Any

import click
from devkit.advisory import AdvisoryError, Level
from devkit_core.base.errors import ArgumentError
from devkit_dist.adapters.cli import (
    echo_json,
    echo_notices,
    exit_on_problems,
    exit_on_warnings,
    fields_line,
    output_settings,
    render_json,
)
from devkit_dist.features.project.models.strict_json import DuplicateKeyError, NonFiniteConstantError, strict_json_loads

BATCH = click.option("--batch", multiple=True, metavar="JSON", help="One nonempty JSON array of independent requests")

type Page = tuple[dict[str, Any], Sequence[AdvisoryError]]
type Outcome = Page | AdvisoryError


def _invalid(reason: str) -> ArgumentError:
    return ArgumentError(
        f"Invalid --batch: {reason}",
        target_files=["--batch"],
        fix="Pass --batch once with a nonempty JSON array of request objects and put all selection and page options inside it.",
    )


def _location(raw: str, error: DuplicateKeyError | NonFiniteConstantError) -> str:
    """Recover coordinates only for diagnostics. Never use this representation for execution."""
    marker = object()
    try:
        rows = json.loads(raw, object_pairs_hook=tuple, parse_constant=lambda _: marker)
    except (ValueError, RecursionError):
        return ""
    if not isinstance(rows, list):
        return ""
    for position, row in enumerate(rows, 1):
        if not isinstance(row, tuple):
            continue
        seen: set[str] = set()
        for key, value in row:
            if isinstance(error, DuplicateKeyError):
                matches = key == error.key and key in seen
            else:
                matches = value is marker or (isinstance(value, list) and marker in value)
            if matches:
                return f"position={position} field={key!r} "
            seen.add(key)
    return ""


def requests[T](
    batch: tuple[str, ...], fields: dict[str, type], build: Callable[..., T], *, required: str | None = None
) -> list[T]:
    """Decode one command's schema. The request constructor checks its ordinary argument constraints."""
    if len(batch) != 1:
        raise _invalid("expected one array")
    ctx = click.get_current_context()
    for name in ctx.params:
        if (
            name not in {"batch", "output_format", "workspace_root", "strict", "verbose", "quiet"}
            and ctx.get_parameter_source(name) is click.core.ParameterSource.COMMANDLINE
        ):
            raise _invalid(f"unexpected outer argument {name}")
    try:
        rows = strict_json_loads(batch[0], reject_constants=True)
    except (DuplicateKeyError, NonFiniteConstantError) as exc:
        raise _invalid(f"{_location(batch[0], exc)}{exc}") from exc
    except (ValueError, RecursionError) as exc:
        raise _invalid(str(exc)) from exc
    if not isinstance(rows, list) or not rows:
        raise _invalid("expected a nonempty array")

    schema = {"limit": int, "offset": int, "namespace": str, **fields}
    result = []
    for position, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise _invalid(f"position={position} expected an object")
        if required and required not in row:
            raise _invalid(f"position={position} missing {required}")
        for key, value in row.items():
            expected = schema.get(key)
            if expected is None or type(value) is not expected:
                raise _invalid(
                    f"position={position} field={key!r} expected {expected.__name__ if expected else 'a known field'}"
                )
            if isinstance(value, list):
                if not value or not all(isinstance(part, str) for part in value):
                    raise _invalid(f"position={position} field={key!r} expected a nonempty string array")
                row[key] = tuple(value)
        try:
            result.append(build(**row))
        except ArgumentError as exc:
            raise ArgumentError(
                f"position={position} {exc.message}", target_files=["--batch", *exc.target_files], fix=exc.fix
            ) from exc
    return result


def emit(outcomes: Sequence[Outcome], render: Callable[[int, dict[str, Any]], None]) -> None:
    """Render pages independently. Group the visible diagnostics only after computing each exit."""
    settings = output_settings()
    results = []
    groups: dict[str, tuple[AdvisoryError, list[int]]] = {}
    for position, outcome in enumerate(outcomes, 1):
        if isinstance(outcome, AdvisoryError):
            if outcome.level is not Level.ERROR:
                raise outcome
            data = None
            issues = [*getattr(outcome, "notices", ()), outcome]
            code = int(outcome.exit_code)
        else:
            data, issues = outcome
            code = int(settings.strict and any(issue.level is Level.WARNING for issue in issues))
        if settings.json:
            results.append({"position": position, "exit_code": code, "data": data})
        else:
            click.echo(fields_line("REQUEST", position=position))
            if data is not None:
                render(position, data)
        for issue in issues:
            _, positions = groups.setdefault(render_json(issue.to_dict()), (issue, []))
            if not positions or positions[-1] != position:
                positions.append(position)

    if settings.json:
        errors, notices = [], []
        for issue, positions in groups.values():
            collection = errors if issue.level is Level.ERROR else notices
            collection.append({**issue.to_dict(), "positions": positions})
        echo_json({"results": results, "errors": errors, "notices": notices})
    failures, warnings = [], []
    for issue, positions in groups.values():
        tagged = copy(issue)
        tagged.message = f"requests={','.join(map(str, positions))} {issue.message}"
        (failures if issue.level is Level.ERROR else warnings).append(tagged)
    if not settings.json:
        echo_notices(warnings)
    exit_on_problems(failures)
    exit_on_warnings(warnings)
