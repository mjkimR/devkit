"""Distribution selection CLI adapters."""

from __future__ import annotations

from collections.abc import Callable

import click
from devkit_core.base.errors import ArgumentError
from devkit_core.core.git import repository_facts

from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    echo_notices,
    exit_on_problems,
    exit_on_warnings,
    fields_line,
    is_json,
    resolve_root,
)
from devkit_dist.base.invocation import devkit_command
from devkit_dist.features.distribution.models.settings import (
    AGENT_NAMES,
    DEFAULT_PRESET,
    SLUG,
    global_command,
)
from devkit_dist.features.distribution.usecases.commands import (
    AddGlobal,
    AddSelection,
    InspectGlobal,
    InspectProject,
    ListGlobal,
    ListProject,
    RecoverGlobal,
    RemoveGlobal,
    RemoveSelection,
    SyncGlobal,
    SyncSelection,
)
from devkit_dist.features.distribution.usecases.sync import RecoverProject

from .output import WORKSPACE, _json_command, _report


def _parse_selections(values: tuple[str, ...], param_hint: str) -> dict[str, list[str]]:
    """Parse ``bundle[:preset]`` values; repeating a bundle selects a union, a bare bundle its default preset.

    A bare bundle is recorded as ``DEFAULT_PRESET``, so ``starter starter:extra`` keeps the default preset.
    """
    selected: dict[str, list[str]] = {}
    for value in values:
        name, separator, preset = value.partition(":")
        if not SLUG.fullmatch(name) or (separator and not SLUG.fullmatch(preset)):
            raise ArgumentError(
                f"{param_hint}: expected bundle[:preset] slugs: {value}",
                target_files=[param_hint],
                fix="Pass lowercase bundle slugs, each optionally followed by a colon and a lowercase preset slug, such as starter:extra",
            )
        presets = selected.setdefault(name, [])
        entry = preset if separator else DEFAULT_PRESET
        if entry not in presets:
            presets.append(entry)
    return selected


GLOBAL = click.option(
    "--global",
    "global_scope",
    is_flag=True,
    help="Use the user-global installation (~/.config/devkit and the hosts' user asset directories), not a workspace.",
)


def _refuse_global_workspace(global_scope: bool, workspace_root: str | None) -> None:
    """``ARGUMENT_INVALID`` for ``--global`` with ``--workspace-root``: the global installation has no workspace."""
    if global_scope and workspace_root is not None:
        raise ArgumentError(
            "--global cannot be combined with --workspace-root",
            target_files=["--global", "--workspace-root"],
            fix="Pass --global for the user-global installation or --workspace-root for a workspace, not both",
        )


def _refuse_combined(flag: str, command: Callable[[str], str] = devkit_command, **values: object) -> None:
    """``ARGUMENT_INVALID`` when ``flag`` (``--locked``, ``--recover``) comes with any other selection or mode flag.

    ``values`` maps each other flag's parameter name to its value; a set one is named as ``--<name>``. ``command``
    renders the devkit commands the fix names (``global_command`` at global scope).
    """
    names = {"agents": "--agent", "presets": "--preset"}
    combined = [names.get(name, f"--{name.replace('_', '-')}") for name, value in values.items() if value]
    if not combined:
        return
    fixes = {
        "--locked": f"Run `{command('sync --locked')}` alone; `{command('sync --check')}` previews without writing",
        "--recover": f"Run `{command('sync --recover')}` alone, then `{command('sync')}` with the other flags",
    }
    raise ArgumentError(
        f"{flag} cannot be combined with {', '.join(combined)}",
        target_files=[flag, *combined],
        fix=fixes[flag],
    )


@click.command()
@WORKSPACE
@GLOBAL
@click.option("--agent", "agents", multiple=True, type=click.Choice(AGENT_NAMES), help="Set agent targets.")
@click.option("--no-agents", is_flag=True, help="Clear agent targets.")
@click.option(
    "--preset",
    "presets",
    multiple=True,
    help="Select bundle[:preset]; a bare bundle uses its default preset; repeat a bundle for a union.",
)
@click.option("--no-save", is_flag=True, help="Apply selection flags to this run without editing .devkit/config.toml.")
@click.option("--dry-run", is_flag=True, help="Report planned actions without writing files or configuration.")
@click.option("--check", is_flag=True, help="Read-only check; exit 1 when synchronization is needed, 2 on error.")
@click.option(
    "--locked",
    is_flag=True,
    help="Only restore files the receipt records; write nothing and exit 1 when committed files would change.",
)
@click.option(
    "--recover",
    is_flag=True,
    help="Only roll back an interrupted synchronization, without overwriting later edits, and exit.",
)
@FORMAT_OPTION
@boundary
def sync(
    workspace_root: str | None,
    global_scope: bool,
    agents: tuple[str, ...],
    no_agents: bool,
    presets: tuple[str, ...],
    no_save: bool,
    dry_run: bool,
    check: bool,
    locked: bool,
    recover: bool,
    output_format: str,
) -> None:
    """Synchronize the bundles selected in .devkit/config.toml into a project.

    `--locked` is for a fresh clone, a new worktree and CI: it restores the
    Git-ignored copies the committed receipt records and never changes the
    receipt, the root AGENTS.md block or seeded files. `--recover` only rolls
    back the journal an interrupted synchronization left and prints
    [RECOVER: files=<n>]; run `devkit sync` afterwards.

    `--global` synchronizes the user-global installation instead: the bundles
    ~/.config/devkit/config.toml selects, deployed into each host's user asset
    directory. It accepts every flag but `--locked` and `--workspace-root`.
    """
    _refuse_global_workspace(global_scope, workspace_root)
    if global_scope and locked:
        raise ArgumentError(
            "--global cannot be combined with --locked: the global receipt is never committed",
            target_files=["--global", "--locked"],
            fix="Run the global synchronization without --locked",
        )
    if recover:
        _refuse_combined(
            "--recover",
            global_command if global_scope else devkit_command,
            agents=agents,
            no_agents=no_agents,
            presets=presets,
            no_save=no_save,
            dry_run=dry_run,
            check=check,
            locked=locked,
        )
        recovered = (
            RecoverGlobal().execute() if global_scope else RecoverProject().execute(resolve_root(workspace_root))
        )
        if is_json(output_format):
            echo_json({"recovered_files": recovered})
        else:
            click.echo(fields_line("RECOVER", files=recovered))
        return
    if agents and no_agents:
        raise ArgumentError(
            "--agent and --no-agents cannot be combined",
            target_files=["--agent", "--no-agents"],
            fix="Pass --agent to set agent targets or --no-agents to clear them, not both",
        )
    if locked:
        _refuse_combined(
            "--locked",
            agents=agents,
            no_agents=no_agents,
            presets=presets,
            no_save=no_save,
            dry_run=dry_run,
            check=check,
        )
    requested = _parse_selections(presets, "--preset")
    active_agents = [] if no_agents else (list(agents) if agents else None)
    if global_scope:
        result = SyncGlobal().execute(
            agents=active_agents, presets=requested, save=not no_save, dry_run=dry_run or check
        )
        _report(result, output_format, check=check, global_scope=True)
        return
    # One scope from root resolution through the post-sync extensions; ``sync_project`` opens it otherwise.
    with repository_facts():
        result = SyncSelection().execute(
            resolve_root(workspace_root),
            save=not no_save,
            agents=active_agents,
            presets=requested,
            dry_run=dry_run or check,
            check=check,
            locked=locked,
        )
    _report(result, output_format, check=check)


@click.command()
@click.argument("selections", nargs=-1, required=True)
@WORKSPACE
@GLOBAL
@click.option("--dry-run", is_flag=True, help="Preview without editing configuration or files.")
@FORMAT_OPTION
@boundary
def add(
    selections: tuple[str, ...], workspace_root: str | None, global_scope: bool, dry_run: bool, output_format: str
) -> None:
    """Add bundle[:preset] to the selection in .devkit/config.toml and synchronize.

    Presets join those the bundle already deploys; `sync --preset` replaces a
    bundle's presets instead. Without a preset, the bundle's default preset is
    recorded by name. `--global` edits ~/.config/devkit/config.toml and
    synchronizes the user-global installation.
    """
    _refuse_global_workspace(global_scope, workspace_root)
    requested = _parse_selections(selections, "SELECTIONS")
    if global_scope:
        _report(AddGlobal().execute(requested, dry_run=dry_run), output_format, global_scope=True)
        return
    _report(
        AddSelection().execute(
            resolve_root(workspace_root),
            requested,
            dry_run=dry_run,
        ),
        output_format,
    )


@click.command()
@click.argument("bundles", nargs=-1, required=True)
@WORKSPACE
@GLOBAL
@click.option("--dry-run", is_flag=True, help="Preview without editing configuration or files.")
@FORMAT_OPTION
@boundary
def remove(
    bundles: tuple[str, ...], workspace_root: str | None, global_scope: bool, dry_run: bool, output_format: str
) -> None:
    """Deselect bundles in .devkit/config.toml and synchronize.

    An auto-selected bundle is recorded as `<bundle> = false` so it is not
    selected by default again; `devkit add` selects it again. A deployed bundle
    whose package is no longer installed only leaves the receipt. `--global`
    edits ~/.config/devkit/config.toml and prunes the user-global installation.
    """
    _refuse_global_workspace(global_scope, workspace_root)
    if global_scope:
        _report(RemoveGlobal().execute(bundles, dry_run=dry_run), output_format, global_scope=True)
        return
    _report(RemoveSelection().execute(resolve_root(workspace_root), bundles, dry_run=dry_run), output_format)


@click.command()
@WORKSPACE
@GLOBAL
@click.option(
    "--bundles",
    is_flag=True,
    help="Instead list installed bundles, their selection state and the synchronized asset paths.",
)
@_json_command
def status(workspace_root: str | None, global_scope: bool, bundles: bool) -> None:
    """Report the installed state against the receipt without writing anything.

    Problems (a missing, stale, modified, mode-mismatched, symlinked or
    non-regular managed file, a symlinked or malformed root AGENTS.md, a selected bundle
    whose package fails to load, a pending journal, override drift under
    override_drift = "block") are listed under errors in the JSON result; any
    exits 1. Warnings and notices (override drift under the default "warn", a
    package the project does not deploy that fails to load) are listed under
    notices. Output is JSON only: nothing is repeated on stderr. This is a
    diagnostic report, not the readiness gate: `devkit sync --check` exiting 0
    says the checkout is synchronized.

    `--bundles` instead lists installed bundles, their presets and selection
    state, and the synchronized asset paths, seeded files and overrides the
    receipt records; an installed package the project does not deploy that
    fails to load is a warning under notices.

    `--global` reports the user-global installation instead, without the
    workspace-only entries (guidance block, seeded files, overrides, host hooks).
    """
    _refuse_global_workspace(global_scope, workspace_root)
    if bundles:
        listing = ListGlobal().execute() if global_scope else ListProject().execute(resolve_root(workspace_root))
        echo_json(listing.to_dict())
        echo_notices(listing.notices)
        exit_on_warnings(listing.notices)
        return
    report = InspectGlobal().execute() if global_scope else InspectProject().execute(resolve_root(workspace_root))
    echo_json(report.to_dict())
    echo_notices(report.notices)
    exit_on_problems(report.errors, report=True)
    exit_on_warnings(report.notices)
