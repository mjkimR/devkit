"""Optional working notes for one independently verified assignment."""

from __future__ import annotations

import sys

import click

_OPERATIONS = {
    "bind": "Bind a caller to an assignment as the authorized Host.",
    "checkpoint": "Save changes against the caller's observed generation and revision.",
    "refresh": "Read the caller's current brief after independent confirmation.",
    "retire": "Remove a stopped assignment's note as the authorized Host.",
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

    Bare refresh reads no input and withholds notes. Obtain a current brief before confirming.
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
    def run(workspace_root: str | None, output_format: str, **flags: bool) -> None:
        from devkit_dist.features.project.usecases.working_context import WorkingContext

        root = resolve_root(workspace_root)
        raw = b"" if operation == "refresh" and not flags["confirm"] else sys.stdin.buffer.read()
        result = WorkingContext().execute(root, operation, raw, **flags)
        if is_json(output_format):
            echo_json(result)
            return
        links = result.pop("evidence", [])
        click.echo(sentinel("CONTEXT", operation, **result))
        if isinstance(links, list):
            for link in links:
                click.echo(sentinel("EVIDENCE", link))

    if operation == "refresh":
        click.option("--confirm", is_flag=True, help="Read independently confirmed assignment evidence from stdin.")(
            run
        )
        click.option("--evidence", is_flag=True, help="Include saved evidence links.")(run)
    if operation == "bind":
        click.option("--replace", is_flag=True, help="Replace a stopped binding with a fresh generation.")(run)
    if operation in {"bind", "retire"}:
        click.option("--preview", is_flag=True, help="Show only the version before replacement or retirement.")(run)
    return run
