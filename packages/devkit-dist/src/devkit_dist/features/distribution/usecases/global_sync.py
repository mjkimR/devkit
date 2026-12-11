"""``devkit sync|add|remove|status --global``: the user-global installation (CAP-DIST-global-scope).

The installation is rooted at the home directory (``GLOBAL_LAYOUT``): state under ``.config/devkit/``, projections
in each host's user asset directory. It reuses the workspace receipt, lock, journal, ownership and pruning; it runs
no Git, ignore, guidance-block, seed, override or post-sync step, selects only what its ``config.toml`` names and
admits only eligible assets. Every advisory it raises or returns names devkit commands in the global form.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any

from devkit.advisory import AdvisoryError, ExitCode
from devkit_core.base.errors import ArgumentError

from devkit_dist.base.errors import ConfigError
from devkit_dist.features.distribution.models.content import Content, signature
from devkit_dist.features.distribution.models.errors import (
    ConflictError,
    NotSynchronizedError,
    PendingTransactionError,
    SelectionError,
    StrayFilesNotice,
    ToolVersionChangedNotice,
    UnprojectedNotice,
    UnsafeWorkspaceError,
)
from devkit_dist.features.distribution.models.layout import GLOBAL_LAYOUT
from devkit_dist.features.distribution.models.results import Action, SyncResult, selection_json, tool_json
from devkit_dist.features.distribution.models.settings import GLOBAL_DIRS, global_command
from devkit_dist.features.distribution.services.installation.config import (
    ProjectConfig,
    retained_selection,
)
from devkit_dist.features.distribution.services.installation.discovery import (
    InstalledBundle,
    unusable_bundles,
    unusable_notices,
)
from devkit_dist.features.distribution.services.installation.global_scope import (
    CONFIG_DISPLAY,
    GlobalConfig,
    GlobalConfigUpdate,
    downgrade_notices,
    global_advisories,
    globalize,
    read_global_config,
    require_eligible,
)
from devkit_dist.features.distribution.services.installation.inventory import Inventory, desired_inventory
from devkit_dist.features.distribution.services.installation.receipt import read_receipt, receipt_content
from devkit_dist.features.distribution.services.installation.transaction import (
    apply_changes,
    pending_journal,
    project_lock,
    recover_locked,
    require_no_journal,
    require_writable,
)
from devkit_dist.features.distribution.services.installation.workspace import linked_components
from devkit_dist.features.distribution.services.subagents import validate_role_overrides
from devkit_dist.features.distribution.usecases.status import FilesStatus, InstalledEntry, ProjectListing, files_status
from devkit_dist.features.distribution.usecases.sync import (
    Conflicts,
    plan_managed_files,
    read_deployed,
    record_deployed,
    stray_managed_files,
    tool_identity,
    without_tool,
)
from devkit_dist.features.project.repositories.receipt import FileRecord, Receipt, Selection

LAYOUT = GLOBAL_LAYOUT
# State paths checked for symbolic links before the lock is taken, so taking it never writes through a link.
STATE_PATHS = (LAYOUT.lock, LAYOUT.journal, LAYOUT.receipt, LAYOUT.config, LAYOUT.deployed, f"{LAYOUT.managed}/x")
_EMPTY_SELECTION = Selection((), MappingProxyType({}))


def require_home(home: Path) -> Path:
    """``home`` as an absolute path without a leading ``//`` (symbolic links kept, so projections cite the path the
    user knows) when it is an existing directory; ``ARGUMENT_INVALID`` otherwise."""
    if not home.is_absolute() or not home.is_dir():
        raise ArgumentError(
            f"home directory is not an absolute path to a directory: {home}",
            target_files=["HOME"],
            fix="Set HOME to the absolute path of your home directory, then run the command again",
        )
    return Path("/" + str(home).lstrip("/"))


def _links_error(linked: list[str]) -> UnsafeWorkspaceError:
    return UnsafeWorkspaceError(
        f"symbolic links below the home directory: {', '.join(f'~/{name}' for name in linked)}",
        target_files=[f"~/{name}" for name in linked],
        what_to_report="Whether to replace each link with a real directory or file; devkit never reads or writes"
        " through a symbolic link and never removes one",
        fix=f"Move each link out of the way, then run `{global_command('sync')}`",
    )


def _candidate_destinations(installed: Iterable[InstalledBundle]) -> list[str]:
    """Every global destination an eligible asset of ``installed`` could take, for naming all links at once."""
    names = []
    for item in installed:
        for asset in item.bundle.assets:
            if asset.kind not in {"skill", "subagent"} or not asset.global_eligible:
                continue
            for skills, subagents in GLOBAL_DIRS.values():
                names.append(f"{skills}/{asset.id}/x" if asset.kind == "skill" else f"{subagents}/{asset.id}.x")
    return names


def refuse_state_links(root: Path, installed: Iterable[InstalledBundle]) -> None:
    """``WORKSPACE_UNSAFE`` when a component of the global state directory is a symbolic link.

    The refusal also names the links at the destinations any installed eligible asset could take, so one run lists
    every link to fix even though the selection behind the linked state cannot be read.
    """
    if linked_components(root, STATE_PATHS):
        raise _links_error(linked_components(root, [*STATE_PATHS, *_candidate_destinations(installed)]))


def _selection(
    installed: list[InstalledBundle],
    config: ProjectConfig,
    previous: Receipt | None,
    agents: list[str] | None,
    presets: dict[str, list[str]] | None,
    deselect: Iterable[str],
) -> Selection:
    """The configuration's ``[presets]`` (never ``auto_select``), deployed bundles without a usable package, and the
    one-run layers."""
    active = {**retained_selection(installed, config, previous), **config.presets, **(presets or {})}
    for name in deselect:
        active.pop(name, None)
    unusable_notices(installed, active)
    missing = sorted(set(active) - {item.bundle.name for item in installed})
    if missing:
        deployed = [name for name in missing if name not in config.presets and name not in (presets or {})]
        raise _missing_error(missing, deployed)
    return Selection(
        tuple(sorted(set(agents)) if agents is not None else config.agents),
        MappingProxyType({name: tuple(sorted(set(values))) for name, values in sorted(active.items())}),
    )


def _missing_error(missing: list[str], deployed: list[str]) -> SelectionError:
    """``SELECTION_INVALID`` for globally selected bundles the environment running ``devkit`` does not provide."""
    receipt = f"~/{LAYOUT.receipt}"
    configured = [name for name in missing if name not in deployed]
    return SelectionError(
        f"selected bundle is not installed: {', '.join(missing)}"
        + (f" (deployed per {receipt}{'' if deployed == missing else ': ' + ', '.join(deployed)})" if deployed else ""),
        "To keep it instead, install the package that ships it into the environment that runs `devkit` (a uv tool:"
        " `uv tool install` it again with `--with <package>`)",
        fix=global_command(f"remove {' '.join(missing)}"),
        target_files=[*([CONFIG_DISPLAY] if configured else []), *([receipt] if deployed else [])],
    )


def _role_overrides(config: ProjectConfig, installed: list[InstalledBundle], selected: set[str]) -> None:
    """The workspace ``[subagents]`` checks, reported against the global ``config.toml``."""
    try:
        validate_role_overrides(config.subagents, installed, selected, unusable=unusable_bundles(installed))
    except ConfigError as exc:
        raise ConfigError(
            exc.message,
            target_files=[CONFIG_DISPLAY],
            fix=(exc.fix or "").replace(".devkit/config.toml", CONFIG_DISPLAY) or None,
        ) from exc


def _read_consistently[T](root: Path, read: Callable[[], T]) -> T:
    """``read`` under the shared lock, or without it before any writer created the lock file, so it writes nothing.

    A first writer creates the lock file before its journal and files, so a lock-free read during which the file
    appeared may have seen a half-applied run, whether it returned or raised (a pending journal, a conflict): it is
    repeated under the shared lock, which waits for the writer.
    """
    if not (root / LAYOUT.lock).exists():
        try:
            result = read()
        except Exception:
            if not (root / LAYOUT.lock).exists():
                raise
        else:
            if not (root / LAYOUT.lock).exists():
                return result
    with project_lock(root, shared=True, layout=LAYOUT):
        return read()


def _conflict_error(conflicts: Conflicts) -> ConflictError | None:
    """The global ``SYNC_CONFLICT``: unowned destinations and edited files, whose only fix is discarding the edit
    (there are no global overrides)."""
    parts: list[tuple[str, str, str]] = []
    sync = global_command("sync")
    if conflicts.edited:
        files = ", ".join(conflicts.edited)
        parts.append(
            (
                f"managed files were edited: {files}",
                f"Restore or delete {files} (keep a copy elsewhere if you need the edits), then run `{sync}`",
                f"Whether to discard the edits to {files}; global installations have no overrides",
            )
        )
    if conflicts.unowned:
        files = ", ".join(conflicts.unowned)
        parts.append(
            (
                f"unowned destinations already exist: {files}",
                f"Move each unowned file out of the way (or delete it), then run `{sync}`",
                f"Whether {files} may be replaced by the bundle's files; devkit does not overwrite files it does not"
                " own",
            )
        )
    if not parts:
        return None
    return ConflictError(
        "; ".join(part[0] for part in parts),
        target_files=[*(f"~/{name}" for name in conflicts.edited), *(f"~/{name}" for name in conflicts.unowned)],
        fix="; ".join(part[1] for part in parts),
        what_to_report="; ".join(part[2] for part in parts),
    )


def _receipt(selection: Selection, inventory: Inventory) -> Receipt:
    return Receipt(
        schema=1,
        packages=tuple(inventory.packages),
        selection=selection,
        asset_records=tuple(inventory.assets),
        file_records=MappingProxyType(
            {name: FileRecord(*signature(content)) for name, content in sorted(inventory.files.items())}
        ),
        tool=tool_identity(),
    )


def _plan_receipt(
    previous: Receipt | None, receipt: Receipt, changes: dict[str, Content | None], actions: list[Action]
) -> list[AdvisoryError]:
    """Add the receipt write when anything else changes; a running tool version alone rewrites nothing."""
    if (
        previous is not None
        and without_tool(receipt) == without_tool(previous)
        and (not changes or receipt.tool == previous.tool)
    ):
        return []
    changes[LAYOUT.receipt] = receipt_content(receipt)
    actions.append(Action(LAYOUT.receipt, "update" if previous else "create"))
    before, after = (previous.tool if previous is not None else None), receipt.tool
    if before is None or after is None or before == after:
        return []
    return [ToolVersionChangedNotice(f"{before.package} {before.version} -> {after.package} {after.version}")]


def _unprojected(inventory: Inventory) -> list[AdvisoryError]:
    if not inventory.unprojected:
        return []
    items = [f"{item.bundle}:{item.asset} ({item.agent})" for item in inventory.unprojected]
    return [
        UnprojectedNotice(
            f"skills and subagents without a variant for a selected agent were not projected: {', '.join(items)}",
            "the bundle can add the variant (or, for a subagent, ship a role contract); "
            f"narrow `agents` in {CONFIG_DISPLAY}",
            target_files=[CONFIG_DISPLAY],
        )
    ]


def _empty_result(dry_run: bool) -> SyncResult:
    return SyncResult(dry_run, _EMPTY_SELECTION, [], [], [], drift=[], stray=[], unprojected=[], unselected=[])


def sync_global(
    root: Path,
    installed: list[InstalledBundle],
    *,
    agents: list[str] | None = None,
    presets: dict[str, list[str]] | None = None,
    deselect: Iterable[str] = (),
    dry_run: bool = False,
    save: Callable[[], GlobalConfigUpdate] | None = None,
) -> SyncResult:
    """Converge the user-global installation under ``root`` (the home directory) to its selection, all or nothing.

    ``save`` renders a ``config.toml`` edit under the lock (``add --global``, ``remove --global``); the sync writes it
    in the same transaction. ``dry_run`` (``--dry-run``, ``--check``) plans without writing anything, not even the
    state directory. With no configuration, no receipt and no one-run selection there is nothing to do.
    """
    with global_advisories():
        root = require_home(root)
        refuse_state_links(root, installed)
        if (
            save is None
            and not presets
            and not any((root / path).exists() for path in (LAYOUT.config, LAYOUT.receipt, LAYOUT.journal))
        ):
            return _empty_result(dry_run)
        if not dry_run and not (root / LAYOUT.lock).exists():
            # The first writer plans once without the lock, so a refused selection writes nothing, not even the lock.
            # A failure that coincides with another writer creating the lock is that writer's state: the exclusive
            # lock below reports it (LOCK_HELD) or plans again once it finished.
            try:
                _commit(root, installed, agents, presets, deselect, True, save() if save is not None else None)
            except Exception:
                if not (root / LAYOUT.lock).exists():
                    raise
        if dry_run:
            result = _read_consistently(
                root, lambda: _commit(root, installed, agents, presets, deselect, True, save() if save else None)
            )
        else:
            with project_lock(root, layout=LAYOUT):
                update = save() if save is not None else None
                result = _commit(root, installed, agents, presets, deselect, False, update)
    result.notices = [globalize(notice) for notice in result.notices]
    return result


def _commit(
    root: Path,
    installed: list[InstalledBundle],
    agents: list[str] | None,
    presets: dict[str, list[str]] | None,
    deselect: Iterable[str],
    dry_run: bool,
    update: GlobalConfigUpdate | None,
) -> SyncResult:
    require_no_journal(root, LAYOUT)
    configured: GlobalConfig = read_global_config(root, update.text if update is not None else None)
    config = configured.config
    previous = read_receipt(root, check_disk=False, layout=LAYOUT)
    selection = _selection(installed, config, previous, agents, presets, deselect)
    selected = [item for item in installed if item.bundle.name in selection.presets]
    require_eligible(selected, selection.presets)
    _role_overrides(config, installed, set(selection.presets))
    inventory = desired_inventory(
        selected,
        {name: list(values) for name, values in selection.presets.items()},
        list(selection.agents),
        variables=config.variables,
        language=configured.language,
        subagents=config.subagents,
        layout=LAYOUT,
        citation_root=root,
        constitution=False,
    )
    old_files = dict(previous.file_records) if previous else {}
    deployed = read_deployed(root, LAYOUT)
    linked = linked_components(root, [*STATE_PATHS, *old_files, *inventory.files, *deployed])
    if linked:
        raise _links_error(linked)
    changes: dict[str, Content | None] = {}
    actions: list[Action] = []
    conflicts = Conflicts()
    notices: list[AdvisoryError] = [*configured.notices, *unusable_notices(installed, selection.presets)]
    notices.extend(plan_managed_files(root, old_files, deployed, inventory.files, changes, actions, conflicts, LAYOUT))
    conflict = _conflict_error(conflicts)
    if conflict is not None:
        raise conflict
    require_writable(root, changes, LAYOUT)
    receipt = _receipt(selection, inventory)
    if previous is not None:
        notices.extend(downgrade_notices(previous.packages, receipt.packages))
    if update is not None and update.text is not None:
        written = Content(update.text.encode("utf-8"), update.before.mode if update.before else 0o644)
        if update.before is None or update.before.data != written.data:
            changes[LAYOUT.config] = written
            actions.append(Action(LAYOUT.config, "update" if update.before else "create"))
    notices.extend(_plan_receipt(previous, receipt, changes, actions))
    notices.extend(_unprojected(inventory))
    if not dry_run:
        apply_changes(root, changes, LAYOUT)
        record_deployed(
            root,
            {name: FileRecord(*signature(content)) for name, content in inventory.files.items()},
            deployed,
            set(),
            LAYOUT,
        )
    stray = stray_managed_files(root, old_files.keys() | inventory.files.keys(), LAYOUT.managed)
    if stray:
        notices.append(
            StrayFilesNotice(f"unmanaged files under ~/{LAYOUT.managed}/: {', '.join(stray)}", target_files=stray)
        )
    return SyncResult(
        dry_run=dry_run,
        selection=selection,
        packages=list(inventory.packages),
        assets=list(inventory.assets),
        actions=actions,
        drift=[],
        stray=stray,
        unprojected=list(inventory.unprojected),
        unselected=[],
        notices=notices,
    )


def recover_global(root: Path) -> int:
    """Roll back an interrupted global synchronization; the number of files restored."""
    with global_advisories():
        root = require_home(root)
        refuse_state_links(root, ())
        with project_lock(root, layout=LAYOUT):
            return recover_locked(root, LAYOUT)


@dataclass(frozen=True)
class GlobalStatus:
    """``devkit status --global``: the workspace status report without what a global installation never has."""

    receipt: bool
    schema: int | None
    selection: Selection
    files: FilesStatus
    pending_journal: bool
    tool: dict[str, Any]
    errors: list[AdvisoryError] = field(default_factory=list)
    notices: list[AdvisoryError] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "receipt": self.receipt,
            "schema": self.schema,
            "selection": selection_json(self.selection),
            "files": self.files.to_dict(),
            "pending_journal": self.pending_journal,
            "tool": self.tool,
            "errors": [error.to_dict() for error in self.errors],
            "notices": [notice.to_dict() for notice in self.notices],
        }


def _status_problems(files: FilesStatus, journal: bool) -> list[AdvisoryError]:
    findings = ExitCode.FINDINGS
    sync = global_command("sync")
    problems: list[AdvisoryError] = []
    for paths, message in (
        (files.missing, "managed files are missing"),
        (files.stale, "managed files are behind the receipt"),
    ):
        if paths:
            problems.append(
                NotSynchronizedError(f"{message}: {', '.join(paths)}", target_files=paths, exit_code=findings, fix=sync)
            )
    edited = [*files.modified, *files.mode_mismatch]
    if edited:
        names = ", ".join(edited)
        problems.append(
            ConflictError(
                f"managed files were edited: {names}",
                target_files=edited,
                fix=f"Restore or delete {names}, then run `{sync}`",
                what_to_report=f"Whether to discard the edits to {names}; global installations have no overrides",
                exit_code=findings,
            )
        )
    if files.unsafe:
        problems.append(
            UnsafeWorkspaceError(
                f"managed paths are symlinks or not regular files: {', '.join(files.unsafe)}",
                target_files=files.unsafe,
                what_to_report="Whether to replace these paths with the files devkit deploys;"
                " devkit never reads or writes through a symlink",
                exit_code=findings,
            )
        )
    if journal:
        problems.append(PendingTransactionError("an interrupted synchronization left its journal", exit_code=findings))
    return problems


def global_status(root: Path, installed: list[InstalledBundle]) -> GlobalStatus:
    """``devkit status --global``: the global installation against its receipt; reads no workspace, writes nothing."""
    with global_advisories():
        root = require_home(root)
        refuse_state_links(root, ())

        def read() -> tuple[GlobalConfig, Receipt | None, FilesStatus, bool]:
            configured = read_global_config(root)
            receipt = read_receipt(root, check_disk=False, layout=LAYOUT)
            files = files_status(root, dict(receipt.file_records) if receipt else {}, LAYOUT)
            return configured, receipt, files, pending_journal(root, LAYOUT)

        configured, receipt, files, journal = _read_consistently(root, read)
        selected = {**retained_selection(installed, configured.config, receipt), **configured.config.presets}
        problems: list[AdvisoryError] = []
        warnings: list[AdvisoryError] = []
        for name, error in sorted(unusable_bundles(installed).items()):
            (problems if name in selected else warnings).append(error)
        running = tool_identity()
        recorded = receipt.tool if receipt is not None else None
        return GlobalStatus(
            receipt=receipt is not None,
            schema=receipt.schema if receipt is not None else None,
            selection=receipt.selection if receipt is not None else _EMPTY_SELECTION,
            files=files,
            pending_journal=journal,
            tool={
                "running": tool_json(running),
                "recorded": tool_json(recorded) if recorded is not None else None,
                "match": recorded == running if recorded is not None else None,
            },
            errors=[globalize(item) for item in [*problems, *_status_problems(files, journal)]],
            notices=[globalize(item) for item in [*warnings, *configured.notices]],
        )


def global_listing(root: Path, installed: list[InstalledBundle]) -> ProjectListing:
    """``devkit status --global --bundles``: installed bundles with their global selection state."""
    with global_advisories():
        root = require_home(root)
        refuse_state_links(root, ())
        configured, receipt = _read_consistently(
            root, lambda: (read_global_config(root), read_receipt(root, check_disk=False, layout=LAYOUT))
        )
    selected = {**retained_selection(installed, configured.config, receipt), **configured.config.presets}
    entries = [InstalledEntry(item, selected.get(item.bundle.name), False) for item in installed]
    notices = [globalize(item) for item in [*unusable_notices(installed, selected), *configured.notices]]
    if receipt is None:
        return ProjectListing(entries, notices=notices)
    return ProjectListing(entries, receipt.asset_records, notices=notices)
