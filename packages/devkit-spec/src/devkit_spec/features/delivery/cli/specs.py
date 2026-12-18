"""``devkit spec new``: create a spec bundle without a proposal.

Text output: ``[SPEC: SPEC-<slug> path=<bundle dir> workflow=<id|->]``, with a trailing ``namespace=<name>`` when the
bundle reports one (``CreatedSpec.namespace``), and, when ``spec.md`` is bound to a workflow,
``[NEXT_CMD: uv run devkit workflow next --unit <dir>]``. An unbound spec is a ``SPEC_UNBOUND`` notice on stderr.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import click
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_warnings,
    is_json,
    resolve_root,
    sentinel,
    workspace_option,
)

from devkit_spec.features.delivery.cli.task_context import TASK_CONTEXT, single_context
from devkit_spec.features.delivery.usecases.specs import CreateSpecUseCase
from devkit_spec.features.scope.cli.output import echo_registered, registered_dict


@click.command(name="new")
@click.argument("slug")
@click.option("--title", "-t", default=None, help="Spec title [default: the slug]")
@click.option(
    "--task-kind",
    default=None,
    help="task-kind of the work: feature or bugfix; spec.md is bound to sdd-spec-<task-kind> [default: feature]",
)
@click.option(
    "--workflow",
    default=None,
    help="Explicit workflow ID spec.md is bound to, instead of --task-kind [default: sdd-spec-feature]",
)
@click.option(
    "--namespace",
    default=None,
    help="Document namespace of the bundle: global or a registered package [default: the current directory's]",
)
@click.option(
    "--summary",
    default=None,
    help="spec.md's summary: one or two English sentences saying what the spec defines [default: none]",
)
@click.option(
    "--date",
    "day",
    type=click.DateTime(formats=["%Y-%m-%d"]),
    default=None,
    help="Date of the bundle directory and created field, YYYY-MM-DD [default: today]",
)
@TASK_CONTEXT
@workspace_option()
@FORMAT_OPTION
@boundary
def spec_new_cmd(
    slug: str,
    title: str | None,
    task_kind: str | None,
    workflow: str | None,
    namespace: str | None,
    summary: str | None,
    day: datetime | None,
    task_context: tuple[str, ...],
    workspace_root: str | None,
    output_format: str,
) -> None:
    """Create the spec bundle specs/<YYYY-MM>/<YYYYMMDD>-<SLUG>/ (SPEC, PLAN and TASKS skeletons) and bind spec.md."""
    initialized = CreateSpecUseCase().execute(
        resolve_root(workspace_root),
        slug,
        title=title,
        task_kind=task_kind,
        workflow=workflow,
        namespace=namespace,
        summary=summary,
        day=day.date() if day else None,
        cwd=Path.cwd(),
        task_context=single_context(task_context),
    )
    created, registered = initialized.spec, initialized.registered
    if is_json(output_format):
        scope = registered_dict(registered.location, registered.record, registered.token) if registered else None
        echo_json(created.to_dict() | {"scope": scope, "notices": [notice.to_dict() for notice in initialized.notices]})
    else:
        fields = {"namespace": created.namespace} if created.namespace else {}
        click.echo(sentinel("SPEC", created.id, path=created.dir, workflow=created.workflow, **fields))
        if registered is not None:
            echo_registered(registered.location, registered.record, registered.token)
        if created.next_command:
            click.echo(f"[NEXT_CMD: {created.next_command}]")
    echo_notices(initialized.notices)
    exit_on_warnings(initialized.notices)
