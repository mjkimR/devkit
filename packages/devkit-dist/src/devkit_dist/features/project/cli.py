"""Optional working notes for one independently verified assignment."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import click

_OPERATIONS = {
    "bind": "Bind a caller to an assignment as the authorized Host.",
    "checkpoint": (
        "Save one verified assignment. Supply task_context, request, assignment, confirmed=true, generation, "
        "revision and changes in one JSON object on stdin. Git and the bound thread identify this checkout and caller. "
        "A writer cannot save actions masked by a Host correction."
    ),
    "correct": "Update one live child brief as its binding Host against the observed version.",
    "refresh": (
        "Recover up to five reminders without input. Check other pages for omitted decisions. "
        "Inspect clipped fields with --detail and verify the original task and assignment independently before acting."
    ),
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


def _next_refresh(workspace_root: str | None, tag: str | None) -> tuple[str, list[str]]:
    """Keep paging commands on one line without replaying arbitrary input or losing filters."""
    command = "uv run devkit context refresh"
    args = []
    for option, value, variable in (
        ("--workspace-root", workspace_root, "CONTEXT_ROOT"),
        ("--tag", tag, "CONTEXT_TAG"),
    ):
        if value is None:
            continue
        if len(value) <= 120 and value.isprintable() and "[" not in value and "]" not in value:
            args.extend((option, value))
        else:
            command += f' {option} "${{{variable}:?set {variable} to the original {option} value}}"'
    return command, args


def _command(operation: str) -> click.Command:
    from devkit_dist.adapters.cli import (
        FORMAT_OPTION,
        boundary,
        echo_json,
        echo_page,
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
        from devkit_core.base.errors import ArgumentError

        from devkit_dist.features.project.usecases.working_context import WorkingContext

        if (offset := flags.get("offset")) is not None:
            try:
                flags["offset"] = int(offset)
            except ValueError:
                raise ArgumentError("Supply a nonnegative integer for --offset") from None
        root = resolve_root(workspace_root)
        raw = b"" if operation == "refresh" and not flags["confirm"] else sys.stdin.buffer.read()
        start = Path.cwd() if workspace_root is None else None
        result = WorkingContext().execute(root, operation, raw, start=start, **flags)
        if is_json(output_format):
            echo_json(result)
            return
        links = result.pop("evidence", [])
        rows = result.pop("contexts", None)
        page = result.pop("page", None)
        if isinstance(rows, list) and isinstance(page, dict):
            for row in rows:
                click.echo(sentinel("CONTEXT", operation, **result, **row))
            command, args = _next_refresh(workspace_root, flags["tag"])
            echo_page(command, page["total"], page["offset"], page["limit"], page["count"], args)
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
        click.option("--offset", metavar="N", help="Start the page or inspect a single row at zero-based index N.")(run)
        click.option("--detail", is_flag=True, help="Show full fields and progress for one match.")(run)
        click.option("--evidence", is_flag=True, help="Include saved evidence links and imply --detail.")(run)
    if operation == "bind":
        click.option("--replace", is_flag=True, help="Replace a stopped binding with a fresh generation.")(run)
    if operation in {"bind", "correct", "retire"}:
        click.option("--preview", is_flag=True, help="Show only the current version without changing the assignment.")(
            run
        )
    return run
