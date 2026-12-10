"""Agent-first ``devkit adaptive plan`` command adapter."""

from __future__ import annotations

import shlex
from pathlib import Path
from typing import Any

import click
from devkit_core.base.errors import ArgumentError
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

from devkit_adaptive.base.errors import ExtensionsRefused
from devkit_adaptive.features.plan.models.plan import Plan, PlannedRole, PlanRequest
from devkit_adaptive.features.plan.usecases.plan import PlanUseCase

BUNDLE_HELP = (
    "Read this unsynced bundle source directory's extension instead of the project's (no receipt or project "
    "configuration); with --paths and no -w no project is read at all and a batch plan reads no document index"
)


def _sorted(value: Any) -> Any:
    """``value`` with every mapping's keys sorted (lists keep their semantic order), so equal inputs give
    byte-identical JSON."""
    if isinstance(value, dict):
        return {key: _sorted(value[key]) for key in sorted(value)}
    if isinstance(value, list):
        return [_sorted(item) for item in value]
    return value


def _role_lines(planned: PlannedRole) -> list[str]:
    lines = []
    for role in (planned.role, *planned.overlays):
        lines.append(
            sentinel("ROLE", role.id, source=role.source, base=role.base, extends=role.extends, file=role.file)
        )
    return lines


def _print_plan(plan: Plan) -> None:
    for planned in plan.checks:
        check = planned.check
        click.echo(
            sentinel(
                "CHECK",
                check.id,
                tier=check.tier,
                source=check.source,
                paths=",".join(check.paths),
                timeout=check.timeout,
                argv=shlex.join(check.argv),
            )
        )
        if planned.env:
            click.echo(sentinel("ENV", check.id, **dict(planned.env)))
    for planned_role in plan.roles:
        for line in _role_lines(planned_role):
            click.echo(line)
    for target in plan.documents or ():
        click.echo(
            sentinel(
                "DOCUMENT",
                target.path,
                owners=",".join(owner.id for owner in target.owners),
                files=",".join(owner.path for owner in target.owners),
            )
        )
    for path in plan.uncovered or ():
        click.echo(sentinel("UNCOVERED", path))
    summary: dict[str, Any] = {
        "tier": plan.tier,
        "input": plan.mode,
        "task": plan.task,
        "base": plan.base,
        "head": plan.head,
        "changed": len(plan.changed),
        "changed_file": plan.changed_file,
        "checks": len(plan.checks),
        "roles": sum(1 + len(role.overlays) for role in plan.roles),
    }
    if plan.documents is not None:
        summary.update(documents=len(plan.documents), uncovered=len(plan.uncovered or ()))
        summary["document_index"] = plan.document_index
    click.echo(fields_line("PLAN", **summary))


@click.command(name="plan")
@click.option(
    "--tier",
    required=True,
    help="Verification tier: task, batch or gate:<name> (a gate the extensions declare)",
)
@click.option(
    "--paths",
    "paths",
    multiple=True,
    help="Literal workspace-relative changed path, repeatable; needs no Git, sets no check environment",
)
@click.option("--base", default=None, help="Batch base revision: changes of <rev>..HEAD plus uncommitted paths")
@click.option("--task", default=None, help="Recorded task ID: its boundary record's HEAD and changed paths")
@click.option("--bundle", "bundle", default=None, help=BUNDLE_HELP)
@workspace_option()
@FORMAT_OPTION
@BOUNDARY
def plan(
    workspace_root: str | None,
    output_format: str,
    tier: str,
    paths: tuple[str, ...],
    base: str | None,
    task: str | None,
    bundle: str | None,
) -> None:
    """List the checks, roles and (for batch) document targets of one verification tier.

    Checks are listed in extension merge order when their paths cover a changed path (a check without paths always
    applies). With --base or --task the changed paths are written to
    <git-common-dir>/devkit-adaptive/plan/<key>.changed and each check gets DEVKIT_ADAPTIVE_BASE and
    DEVKIT_ADAPTIVE_CHANGED; --paths writes nothing and sets neither. Roles: task none; batch reviewer and documenter
    with their overlays; gate:<name> the gate's roles. A batch plan lists each changed path's owning documents and the
    uncovered paths, and warns ADAPTIVE_PROJECT_CHECK_MISSING when no batch check comes from the project. Runs no
    check and dispatches no role.
    """
    source = None
    if bundle is not None:
        if not bundle.strip():
            raise ArgumentError("--bundle is empty", target_files=["--bundle"], fix="Pass a bundle source directory")
        source = Path(bundle)
    projectless = source is not None and bool(paths) and base is None and task is None and workspace_root is None
    root = None if projectless else resolve_root(workspace_root)
    request = PlanRequest(tier=tier, paths=paths, base=base, task=task, bundle=source)
    try:
        resolved = PlanUseCase().execute(root, request)
    except ExtensionsRefused as refused:
        if is_json(output_format):
            echo_json({"errors": [finding.to_dict() for finding in refused.findings], "notices": []})
        else:
            echo_notices(refused.findings)
        raise SystemExit(1) from None
    if is_json(output_format):
        echo_json(
            _sorted(
                {
                    **resolved.to_dict(),
                    "errors": [],
                    "notices": [notice.to_dict() for notice in resolved.notices],
                }
            )
        )
    else:
        _print_plan(resolved)
    echo_notices(resolved.notices)
    exit_on_warnings(resolved.notices)
