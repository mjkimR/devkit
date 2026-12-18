"""Inspect project policy and, when supplied, the active task's original approach."""

from __future__ import annotations

import click
from devkit_core.base.errors import ArgumentError
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_spec.features.policy.usecases.inspect import InspectPolicyUseCase


def _single_task_context(values: tuple[str, ...]) -> str | None:
    """Reject repeated options rather than silently replacing an earlier reference."""
    if len(values) > 1:
        raise ArgumentError("Supply --task-context once with all matching references in evidence")
    return values[0] if values else None


@click.command(name="policy")
@click.option("--task-context", multiple=True, metavar="JSON", help="One continuation with active task evidence")
@workspace_option()
@FORMAT_OPTION
@boundary
def policy_cmd(task_context: tuple[str, ...], workspace_root: str | None, output_format: str) -> None:
    """Print effective approval, stage, Git, routing and feedback policy; read it before routing or recording
    feedback."""
    root = resolve_root(workspace_root)
    policy, notices = InspectPolicyUseCase().execute(root, task_context=_single_task_context(task_context))
    approvals = policy["approvals"]
    stages_off = policy["stages_off"]
    git = policy["git"]
    routing = policy["routing"]
    feedback = policy["feedback"]
    if is_json(output_format):
        echo_json({**policy, "notices": [notice.to_dict() for notice in notices]})
        exit_on_warnings(notices)
        return
    click.echo(fields_line("DEVELOPMENT_APPROACH", **policy["development"]))
    if "task" in policy:
        click.echo(fields_line("TASK_APPROACH", **policy["task"]))
    for gate, entry in approvals.items():
        click.echo(sentinel("GATE_POLICY", gate, **entry))
    for stage in stages_off:
        click.echo(sentinel("STAGE_POLICY", stage, state="off"))
    click.echo(fields_line("GIT_POLICY", **git))
    click.echo(fields_line("ROUTING_POLICY", **routing))
    click.echo(fields_line("FEEDBACK_POLICY", **feedback))
    echo_notices(notices)
    exit_on_warnings(notices)
