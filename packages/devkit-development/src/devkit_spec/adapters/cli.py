"""The ``devkit spec`` command prefix and the ``--task-context`` option shared by the spec command modules.

The sentinel lines come from ``devkit_dist.adapters.cli`` (``sentinel``, ``fields_line`` and ``echo_page``, on
devkit's one field renderer; ``ARCH-08-1-agent-output`` section 3).
"""

from __future__ import annotations

import click
from devkit_core.base.errors import ArgumentError
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

COMMAND = f"{DEVKIT} spec"

TASK_CONTEXT = click.option(
    "--task-context", multiple=True, metavar="JSON", help="One continuation with active task evidence"
)


def single_context(values: tuple[str, ...]) -> str | None:
    """Preserve raw input for the resolver and reject silent last-value-wins selection."""
    if len(values) > 1:
        raise ArgumentError("Supply --task-context once with all matching references in evidence")
    return values[0] if values else None
