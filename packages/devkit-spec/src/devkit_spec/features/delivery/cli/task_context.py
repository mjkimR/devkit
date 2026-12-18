"""The continuation option shared by guarded delivery commands."""

import click
from devkit_core.base.errors import ArgumentError

TASK_CONTEXT = click.option(
    "--task-context", multiple=True, metavar="JSON", help="One continuation with active task evidence"
)


def single_context(values: tuple[str, ...]) -> str | None:
    """Preserve raw input for the resolver and reject silent last-value-wins selection."""
    if len(values) > 1:
        raise ArgumentError("Supply --task-context once with all matching references in evidence")
    return values[0] if values else None
