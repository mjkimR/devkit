"""Agent-first ``devkit adaptive extensions`` command adapters: ``show`` and ``check``."""

from __future__ import annotations

import shlex
from collections.abc import Sequence
from pathlib import Path

import click
from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    field_value,
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_adaptive.base.errors import ExtensionsRefused
from devkit_adaptive.features.extensions.models.schema import Check, Extensions, Resolution, Source
from devkit_adaptive.features.extensions.usecases.check import CheckExtensionsUseCase
from devkit_adaptive.features.extensions.usecases.resolve import ResolveExtensionsUseCase

BUNDLE_HELP = (
    "Read this unsynced bundle source directory (bundle.toml and adaptive/extension.toml) instead of the project: "
    "no receipt, no project configuration and no project needed; paths print under the given directory"
)


def _inputs(workspace_root: str | None, bundle: str | None) -> tuple[Path | None, Path | None]:
    if bundle is not None:
        if not bundle.strip():
            raise ArgumentError("--bundle is empty", target_files=["--bundle"], fix="Pass a bundle source directory")
        return None, Path(bundle)
    return resolve_root(workspace_root), None


def _joined(values: Sequence[str]) -> str:
    return ",".join(values)


def _check_line(check: Check) -> str:
    return sentinel(
        "CHECK",
        check.id,
        tier=check.tier,
        source=check.source,
        paths=_joined(check.paths),
        timeout=check.timeout,
        argv=shlex.join(check.argv),
    )


def _source_line(source: Source) -> str:
    return sentinel("SOURCE", source.name, kind=source.kind, path=source.path)


def _print_extensions(extensions: Extensions) -> None:
    for source in extensions.sources:
        click.echo(_source_line(source))
    for role in extensions.roles:
        click.echo(sentinel("ROLE", role.id, source=role.source, base=role.base, extends=role.extends, file=role.file))
    for check in (*extensions.task_checks, *extensions.batch_checks):
        click.echo(_check_line(check))
    for gate in extensions.gates:
        click.echo(sentinel("GATE", gate.name, source=gate.source, roles=_joined(gate.roles)))
        for check in gate.checks:
            click.echo(_check_line(check))
    for route in extensions.routes:
        target = {"read": route.read} if route.read is not None else {"skill": route.skill}
        click.echo(fields_line("ROUTE", when=route.when, **target, source=route.source))
    for kind, values in (
        ("ENTRY_READ", extensions.entry_read),
        ("HUB_ONLY", extensions.hub_only),
        ("DOCS_IGNORE", extensions.docs_ignore),
        ("HEADING", extensions.headings),
        ("DISABLED", extensions.disabled),
    ):
        for value in values:
            click.echo(f"[{kind}: {field_value(value)}]")


def _refuse(findings: Sequence[AdvisoryError], output_format: str, payload: dict | None = None) -> None:
    if is_json(output_format):
        echo_json({**(payload or {}), "errors": [finding.to_dict() for finding in findings], "notices": []})
    else:
        echo_notices(findings)
    raise SystemExit(1)


@click.group(name="extensions")
def extensions() -> None:
    """Resolve and validate the adaptive extensions of the selected bundles and the project."""


@extensions.command(name="show")
@click.option("--bundle", "bundle", default=None, help=BUNDLE_HELP)
@workspace_option()
@FORMAT_OPTION
@boundary
def show_cmd(workspace_root: str | None, output_format: str, bundle: str | None) -> None:
    """Print the merged roles, checks, gates, routes, entry documents, hub-only and ignored prefixes and
    current-context headings; exit 1 with the findings, and no merged result, when the extensions are invalid."""
    root, source = _inputs(workspace_root, bundle)
    try:
        resolved = ResolveExtensionsUseCase().execute(root, source)
    except ExtensionsRefused as refused:
        _refuse(refused.findings, output_format)
        return
    if is_json(output_format):
        echo_json({**resolved.to_dict(), "notices": []})
    else:
        _print_extensions(resolved)


@extensions.command(name="check")
@click.option("--bundle", "bundle", default=None, help=BUNDLE_HELP)
@click.option(
    "--resolve-commands",
    is_flag=True,
    help="Also require each check's argv[0] to resolve on this machine (PATH, or the mapped bundle file)",
)
@workspace_option()
@FORMAT_OPTION
@boundary
def check_cmd(workspace_root: str | None, output_format: str, bundle: str | None, resolve_commands: bool) -> None:
    """Validate the extensions and report every invalid item, conflict and (with --resolve-commands) unresolved
    command in one run; exit 1 when any is found."""
    root, source = _inputs(workspace_root, bundle)
    resolution: Resolution = CheckExtensionsUseCase().execute(root, source, resolve_commands)
    result = "pass" if resolution.valid else "fail"
    summary = {
        "result": result,
        "sources": [item.to_dict() for item in resolution.sources],
        "findings": len(resolution.findings),
    }
    if result == "fail":
        if not is_json(output_format):
            click.echo(_summary_line(resolution, result))
        _refuse(resolution.findings, output_format, summary)
        return
    if is_json(output_format):
        echo_json({**summary, "errors": [], "notices": []})
    else:
        click.echo(_summary_line(resolution, result))


def _summary_line(resolution: Resolution, result: str) -> str:
    return fields_line(
        "EXTENSIONS",
        result=result,
        sources=_joined([source.name for source in resolution.sources]),
        findings=len(resolution.findings),
    )
