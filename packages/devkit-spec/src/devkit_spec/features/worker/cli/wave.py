"""Read-only wave graph admission."""

from pathlib import Path

import click
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_spec.features.worker.usecases.check_wave import CheckWaveUseCase


@click.group(name="wave")
def wave_group() -> None:
    """Validate task waves before dispatch."""


@wave_group.command(name="check")
@click.option("--unit", required=True, type=click.Path(path_type=Path), help="Unit directory containing tasks.md")
@workspace_option()
@FORMAT_OPTION
@boundary
def check_cmd(unit: Path, workspace_root: str | None, output_format: str) -> None:
    """Check declared task order, boundaries and handoff entries."""
    status = CheckWaveUseCase().execute(resolve_root(workspace_root), unit)
    if is_json(output_format):
        echo_json({"status": status})
    else:
        click.echo(sentinel("WAVE_CHECK", status))
