"""Optional local working notes for the Host."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import click

_PROOF = "one UTF-8 JSON object on stdin with task_context (active continuation), request, assignment, confirmed=true"
_READ = (
    "Read only on a distinct Codex thread with read access in the retained checkout. "
    "If the thread is missing, shared or uncertain, stop and use the independent handoff. "
    "If no note is available, use the handoff. "
    "For a repeated name use refresh NAME --task-id ID with the verified original ID. "
    "Verify original evidence before acting."
)
_CHANGES = (
    "Use a nonempty changes object. Supply pending and outstanding as a nonblank string each or null to clear. "
    "Use an array of nonblank strings for evidence (links). "
    "Use nonblank strings for progress, next_action, instruction and rationale. "
    "For a correction supply instruction, rationale and next_action together."
)
_OPERATIONS = {
    "bind": (
        f"Start a Host note. Supply {_PROOF}, brief and completion. Use nonblank strings for text fields. "
        "Optional name defaults to assignment. Use one request per task and a unique name per note. "
        "Optional tags (array of unique nonblank strings) and initial changes are saved at revision zero. "
        f"{_CHANGES} "
        "To report a shared thread on an existing note, use shared=true, generation and revision "
        "in place of name, brief, completion, tags and changes."
    ),
    "checkpoint": (
        f"Update one Host note. Supply {_PROOF}, generation, revision and changes. "
        f"Use the returned generation string and nonnegative integer revision. {_CHANGES} "
        "For a correction replace the full instruction and rationale, including active constraints. "
        "Recheck next_action and restate still-open pending questions. "
        "Reaffirm existing outstanding work or clear it with null."
    ),
    "refresh": (
        f"Recover up to five Host reminders without input. {_READ} "
        "Check other pages and inspect clipped fields with --detail. "
        f"Only for an independently verified assignment, use --confirm and supply {_PROOF}."
    ),
    "retire": (
        f"Close one Host note. Supply {_PROOF}, stopped=true, generation and revision. "
        "Stop and drain writes first. Use the exact version preserved in the verified handoff. "
        "Only for a lost version, omit generation and revision with --preview and verify coverage before retiring."
    ),
}


class _ContextGroup(click.Group):
    """Keep project help independent of the command adapters, even when Click lists every operation."""

    def list_commands(self, ctx: click.Context) -> list[str]:
        return list(_OPERATIONS)

    def format_commands(self, ctx: click.Context, formatter: click.HelpFormatter) -> None:
        with formatter.section("Commands"):
            summaries = [(name, help_text.partition(". ")[0] + ".") for name, help_text in _OPERATIONS.items()]
            formatter.write_dl(summaries)

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        return _command(cmd_name) if cmd_name in _OPERATIONS else None


@click.group(
    cls=_ContextGroup,
    help="Keep optional Host notes in this Git checkout for your CODEX_THREAD_ID. "
    f"After context loss, run refresh without input. {_READ}",
)
def context() -> None:
    """Manage the Host's optional notes."""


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
        click.option("--tag", help="List your notes with this tag.")(run)
        click.option("--confirm", is_flag=True, help="Read independently confirmed assignment evidence from stdin.")(
            run
        )
        click.option("--offset", metavar="N", help="Start the page or inspect a single row at zero-based index N.")(run)
        click.option("--detail", is_flag=True, help="Show full fields and progress for one match.")(run)
        click.option("--evidence", is_flag=True, help="Include saved evidence links and imply --detail.")(run)
    if operation == "retire":
        click.option("--preview", is_flag=True, help="Look up a lost version. Verify the handoff separately.")(run)
    return run
