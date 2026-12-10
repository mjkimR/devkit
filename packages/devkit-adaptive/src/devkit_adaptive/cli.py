"""Mount adaptive commands through devkit.commands."""

import click

from devkit_adaptive.features.assignment.cli.commands import assignment
from devkit_adaptive.features.extensions.cli.commands import extensions


@click.group(name="adaptive")
def cli() -> None:
    """Adaptive delegation commands."""


cli.add_command(assignment)
cli.add_command(extensions)
