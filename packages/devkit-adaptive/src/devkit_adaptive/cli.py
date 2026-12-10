"""Mount adaptive commands through devkit.commands."""

import click

from devkit_adaptive.features.boundary.cli.commands import boundary
from devkit_adaptive.features.context.cli.commands import context
from devkit_adaptive.features.extensions.cli.commands import extensions
from devkit_adaptive.features.plan.cli.commands import plan


@click.group(name="adaptive")
def cli() -> None:
    """Adaptive orchestration kernel commands."""


cli.add_command(boundary)
cli.add_command(context)
cli.add_command(extensions)
cli.add_command(plan)
