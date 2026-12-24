"""Agent-first ``devkit adaptive boundary`` command adapters: ``snapshot``, ``check``, ``audit``, ``list`` and
``clear``."""

from collections.abc import Callable
from typing import Any

import click
from devkit_dist.adapters.cli import (
    BOUNDARY,
    FORMAT_OPTION,
    echo_json,
    echo_notices,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_adaptive.features.boundary.models.record import Result
from devkit_adaptive.features.boundary.usecases.audit import AuditBoundaryUseCase
from devkit_adaptive.features.boundary.usecases.check import CheckBoundariesUseCase
from devkit_adaptive.features.boundary.usecases.clear import ClearBoundaryUseCase
from devkit_adaptive.features.boundary.usecases.listing import ListBoundariesUseCase
from devkit_adaptive.features.boundary.usecases.snapshot import SnapshotBoundaryUseCase

TASK_HELP = "Task ID matching ^[a-z0-9][a-z0-9-]{0,39}$"


def _boundary_line(value: dict[str, Any]) -> str:
    return sentinel(
        "BOUNDARY",
        value["task"],
        scope=",".join(value["scope"]),
        worktree=value["worktree"],
        head=value["head"],
        commit=value["commit"],
        dirty_at_assign=len(value["dirty_at_assign"]),
    )


def _print_snapshot(result: Result) -> None:
    click.echo(_boundary_line(result.payload["boundary"]))


def _print_check(result: Result) -> None:
    for overlap in result.payload["overlaps"]:
        first, second = overlap["tasks"]
        for pair in overlap["pairs"]:
            click.echo(sentinel("OVERLAP", first, scope=pair[first], other=second, other_scope=pair[second]))
    click.echo(fields_line("SUMMARY", tasks=len(result.payload["tasks"]), overlaps=len(result.payload["overlaps"])))


def _print_audit(result: Result) -> None:
    payload = result.payload
    for finding in payload["findings"]:
        subject = finding["path"] if finding["path"] is not None else finding["commit"]
        click.echo(sentinel("FINDING", subject, kind=finding["kind"]))
    for other in payload["other_tasks"]:
        click.echo(sentinel("OTHER_TASK", other["task"], changed=len(other["paths"])))
    changed = {*payload["changed_paths"]["committed"], *payload["changed_paths"]["uncommitted"]}
    click.echo(
        fields_line(
            "SUMMARY",
            task=payload["task"],
            base=payload["base"],
            head=payload["head"],
            commits=payload["commits"],
            changed=len(changed),
            findings=len(payload["findings"]),
        )
    )


def _print_list(result: Result) -> None:
    for value in result.payload["boundaries"]:
        observed = value["observed"]
        click.echo(
            sentinel(
                "BOUNDARY",
                value["task"],
                scope=",".join(value["scope"]),
                worktree=value["worktree"],
                worktree_state=observed["worktree_state"],
                head=value["head"],
                current_head=observed["current_head"],
                commit=value["commit"],
                commits=observed["commits"],
                dirty=observed["dirty"],
                recorded_at=value["recorded_at"],
            )
        )
    click.echo(fields_line("SUMMARY", boundaries=len(result.payload["boundaries"])))


def _print_clear(result: Result) -> None:
    click.echo(sentinel("CLEARED", result.payload["cleared"]))


def _emit(result: Result, output_format: str, printer: Callable[[Result], None]) -> None:
    """Write ``result`` as text or as one JSON document with ``errors`` and ``notices``; exit ``1`` on findings."""
    if is_json(output_format):
        echo_json(
            {
                **result.payload,
                "errors": [error.to_dict() for error in result.errors],
                "notices": [notice.to_dict() for notice in result.notices],
            }
        )
    else:
        printer(result)
        echo_notices(result.errors)
    echo_notices(result.notices)
    if result.errors:
        raise SystemExit(1)
    exit_on_warnings(result.notices)


@click.group(name="boundary")
def boundary() -> None:
    """Record each delegated task's boundary and audit its return; no ledger, lock or history."""


@boundary.command(name="snapshot")
@click.option("--task", required=True, help=TASK_HELP)
@click.option(
    "--scope",
    multiple=True,
    help="Literal path prefix or pattern relative to the worktree root the task may change, repeatable; . covers "
    "the worktree; required unless --replace keeps the recorded scope",
)
@click.option(
    "--commit/--no-commit",
    default=None,
    help="Grant or revoke commits; without a grant HEAD must stay at the recorded HEAD [default: not granted, or the "
    "recorded authority under --replace]",
)
@click.option(
    "--worktree",
    help="Present worktree of this repository; defaults to the recorded worktree under --replace, else the one "
    "containing the workspace root",
)
@click.option(
    "--replace",
    is_flag=True,
    help="Record a recorded task again: keep each recorded field not restated and the dirty-at-assignment digests, "
    "and record the current HEAD",
)
@workspace_option()
@FORMAT_OPTION
@BOUNDARY
def snapshot_cmd(
    workspace_root: str | None,
    output_format: str,
    task: str,
    scope: tuple[str, ...],
    commit: bool | None,
    worktree: str | None,
    replace: bool,
) -> None:
    """Record the task worktree, HEAD, scope, commit authority and the digests of the paths dirty now under the
    common Git directory; exit 1 when the task is already recorded and --replace is not given. --replace keeps each
    recorded field the call does not restate and records the current HEAD."""
    result = SnapshotBoundaryUseCase().execute(
        resolve_root(workspace_root), task, list(scope) or None, commit=commit, worktree=worktree, replace=replace
    )
    _emit(result, output_format, _print_snapshot)


@boundary.command(name="check")
@workspace_option()
@FORMAT_OPTION
@BOUNDARY
def check_cmd(workspace_root: str | None, output_format: str) -> None:
    """Report the task scopes recorded in one worktree that overlap on whole path segments; exit 1 when any does."""
    _emit(CheckBoundariesUseCase().execute(resolve_root(workspace_root)), output_format, _print_check)


@boundary.command(name="audit")
@click.option("--task", required=True, help=TASK_HELP)
@workspace_option()
@FORMAT_OPTION
@BOUNDARY
def audit_cmd(workspace_root: str | None, output_format: str, task: str) -> None:
    """Compare the task worktree with its record: changed paths outside the scope, changed hub-only paths, commits
    without commit authority, changed dirty-at-assignment files and a HEAD not descending from the recorded HEAD;
    exit 1 when any is found."""
    _emit(AuditBoundaryUseCase().execute(resolve_root(workspace_root), task), output_format, _print_audit)


@boundary.command(name="list")
@workspace_option()
@FORMAT_OPTION
@BOUNDARY
def list_cmd(workspace_root: str | None, output_format: str) -> None:
    """List each recorded task with its scope, worktree, recorded and current HEAD, commits since and dirty count;
    no claim about whether an agent is still working."""
    _emit(ListBoundariesUseCase().execute(resolve_root(workspace_root)), output_format, _print_list)


@boundary.command(name="clear")
@click.option("--task", required=True, help=TASK_HELP)
@workspace_option()
@FORMAT_OPTION
@BOUNDARY
def clear_cmd(workspace_root: str | None, output_format: str, task: str) -> None:
    """Remove exactly the record of the task; exit 1 when it has none."""
    _emit(ClearBoundaryUseCase().execute(resolve_root(workspace_root), task), output_format, _print_clear)
