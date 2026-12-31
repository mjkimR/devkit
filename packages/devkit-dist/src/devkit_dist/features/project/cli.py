"""Optional working notes for one independently verified assignment."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import click

_OPERATIONS = {
    "bind": "Bind a caller to an assignment as the authorized Host.",
    "checkpoint": "Save changes against the caller's observed generation and revision.",
    "correct": "Update one live child brief as its binding Host against the observed version.",
    "refresh": "Recover reminders without input. Verify independently before acting.",
    "retire": "Close a named investigation by assignment key and version after transfer and stop.",
}


class _ContextGroup(click.Group):
    """Keep project help independent of the command adapters, even when Click lists every operation."""

    def list_commands(self, ctx: click.Context) -> list[str]:
        return list(_OPERATIONS)

    def format_commands(self, ctx: click.Context, formatter: click.HelpFormatter) -> None:
        with formatter.section("Commands"):
            formatter.write_dl(list(_OPERATIONS.items()))

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        return _command(cmd_name) if cmd_name in _OPERATIONS else None


@click.group(cls=_ContextGroup)
def context() -> None:
    """Keep optional local assignment notes. Supply one UTF-8 JSON object on stdin.

    Bare refresh uses only this checkout and bound Codex thread. Verify reminders before acting.
    """


def _command(operation: str) -> click.Command:
    from devkit_dist.adapters.cli import (
        FORMAT_OPTION,
        boundary,
        echo_json,
        is_json,
        resolve_root,
        sentinel,
        workspace_option,
    )

    @click.command(name=operation, help=_OPERATIONS[operation])
    @workspace_option()
    @FORMAT_OPTION
    @boundary
    def run(workspace_root: str | None, output_format: str, **flags: Any) -> None:
        from devkit_dist.features.project.usecases.working_context import WorkingContext

        root = resolve_root(workspace_root)
        raw = b"" if operation == "refresh" and not flags["confirm"] else sys.stdin.buffer.read()
        start = Path.cwd() if workspace_root is None else None
        result = WorkingContext().execute(root, operation, raw, start=start, **flags)
        if is_json(output_format):
            echo_json(result)
            return
        links = result.pop("evidence", [])
        rows = result.pop("contexts", None)
        if isinstance(rows, list):
            for row in rows:
                click.echo(sentinel("CONTEXT", operation, **result, **row))
        else:
            click.echo(sentinel("CONTEXT", operation, **result))
        if isinstance(links, list):
            for link in links:
                click.echo(sentinel("EVIDENCE", link))

    if operation == "refresh":
        click.argument("name", required=False)(run)
        click.option("--task-id", help="Disambiguate NAME by original task ID.")(run)
        click.option("--tag", help="List your assignments with this tag.")(run)
        click.option("--confirm", is_flag=True, help="Read independently confirmed assignment evidence from stdin.")(
            run
        )
        click.option("--evidence", is_flag=True, help="Include saved evidence links.")(run)
    if operation == "bind":
        click.option("--replace", is_flag=True, help="Replace a stopped binding with a fresh generation.")(run)
    if operation in {"bind", "correct", "retire"}:
        click.option("--preview", is_flag=True, help="Show only the current version without changing the assignment.")(
            run
        )
    return run
