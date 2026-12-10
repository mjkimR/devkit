"""Agent-first ``devkit adaptive context`` command adapters: ``check``."""

from __future__ import annotations

from pathlib import Path

import click
from devkit_core.base.errors import ArgumentError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
    workspace_option,
)

from devkit_adaptive.features.context.models.headings import DEFAULT_PATH
from devkit_adaptive.features.context.usecases.check import CheckContextUseCase


def _bundle(value: str | None) -> Path | None:
    if value is None:
        return None
    if not value.strip():
        raise ArgumentError("--bundle is empty", target_files=["--bundle"], fix="Pass a bundle source directory")
    return Path(value)


@click.group(name="context")
def context() -> None:
    """Check the adaptive-dev current-context record."""


@context.command(name="check")
@click.option(
    "--path",
    "path",
    default=None,
    help=f"Current-context record, relative to the worktree top level [default: {DEFAULT_PATH}]",
)
@click.option(
    "--bundle",
    "bundle",
    default=None,
    help="Take the extension headings from this unsynced bundle source directory instead of the project",
)
@workspace_option()
@FORMAT_OPTION
@boundary
def check_cmd(workspace_root: str | None, output_format: str, path: str | None, bundle: str | None) -> None:
    """Check the record's H1 title, its Source: line and every kernel and extension H2 heading (exit 1 on any
    missing one), then warn when commits after Source changed paths other than the record. Writes nothing."""
    result = CheckContextUseCase().execute(resolve_root(workspace_root), path, _bundle(bundle))
    if is_json(output_format):
        echo_json(
            {
                **result.to_dict(),
                "errors": [error.to_dict() for error in result.errors],
                "notices": [notice.to_dict() for notice in result.notices],
            }
        )
    else:
        stale = None if result.stale is None else ("yes" if result.stale else "no")
        click.echo(fields_line("CONTEXT", path=result.path, source=result.source, result=result.result, stale=stale))
        echo_notices((*result.errors, *result.notices))
    if result.errors:
        raise SystemExit(1)
    exit_on_warnings(result.notices)
