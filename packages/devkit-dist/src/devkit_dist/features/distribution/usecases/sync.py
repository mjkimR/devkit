"""``devkit sync``: converge a workspace to its selection, all or nothing."""

from __future__ import annotations

import dataclasses
import json
import re
import tomllib
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from importlib import metadata
from pathlib import Path, PurePosixPath
from types import MappingProxyType

from devkit.advisory import AdvisoryError, ExitCode
from devkit_core.base.errors import ArgumentError, FrontmatterError
from devkit_core.base.usecase import BaseUseCase
from devkit_core.core import frontmatter
from devkit_core.core.git import repository_facts, tracked_paths

from devkit_dist.base.docs_layout import GUIDE_PATHS, check_docs_root, is_managed_guide, render_guide
from devkit_dist.base.errors import ConfigError
from devkit_dist.base.invocation import devkit_command
from devkit_dist.features.distribution.models.content import Content, json_content, same_content, signature
from devkit_dist.features.distribution.models.errors import (
    BundleAutoSelectedNotice,
    BundleUnselectedNotice,
    ConflictError,
    OrphanLeftNotice,
    ReceiptStaleError,
    StrayFilesNotice,
    ToolVersionChangedNotice,
    UnprojectedNotice,
    UnsafeWorkspaceError,
)
from devkit_dist.features.distribution.models.layout import Layout
from devkit_dist.features.distribution.models.results import Action, SyncResult, Unselected
from devkit_dist.features.distribution.models.subagents import SubagentPolicy
from devkit_dist.features.distribution.repositories.projection_git import projection_git_notices
from devkit_dist.features.distribution.services.bundles.subagents import SUBAGENT_DIRS
from devkit_dist.features.distribution.services.bundles.templates import Scalar
from devkit_dist.features.distribution.services.installation import guidance_block, local_render
from devkit_dist.features.distribution.services.installation.config import (
    ConfigUpdate,
    ProjectConfig,
    default_selection,
    effective_selection,
    missing_selection_error,
    parse_config,
    read_config,
)
from devkit_dist.features.distribution.services.installation.discovery import (
    InstalledBundle,
    unusable_bundles,
    unusable_notices,
)
from devkit_dist.features.distribution.services.installation.engines import engine_notices
from devkit_dist.features.distribution.services.installation.extensions import run_post_sync, run_post_sync_preview
from devkit_dist.features.distribution.services.installation.global_scope import overlap_notices
from devkit_dist.features.distribution.services.installation.host_hooks import plan_host_hooks
from devkit_dist.features.distribution.services.installation.inventory import (
    Inventory,
    Seed,
    desired_inventory,
)
from devkit_dist.features.distribution.services.installation.overrides import (
    Drift,
    copy_overrides,
    drift_advisory,
    moved,
    orphaned_advisory,
    orphaned_overrides,
    overridden_files,
    primary_path,
    record_overridden,
)
from devkit_dist.features.distribution.services.installation.receipt import read_receipt, receipt_content, receipt_json
from devkit_dist.features.distribution.services.installation.transaction import (
    apply_changes,
    atomic_write,
    project_lock,
    recover_locked,
    require_no_journal,
    require_writable,
)
from devkit_dist.features.distribution.services.installation.workspace import (
    AGENTS_FILE,
    DEPLOYED,
    DEVKIT_GITIGNORE,
    DEVKIT_GITIGNORE_TEXT,
    SEEN_BUNDLES,
    WORKSPACE_LAYOUT,
    checked_path,
    directory_at,
    occupied,
    owned_prefix,
    project_path,
    snapshot,
)
from devkit_dist.features.distribution.services.subagents import validate_role_overrides
from devkit_dist.features.host import CodexAdapter
from devkit_dist.features.project import deprecated_table_notices
from devkit_dist.features.project.repositories.local_config import LOCAL_CONFIG_PATH
from devkit_dist.features.project.repositories.project import git_toplevel, require_devkit_root
from devkit_dist.features.project.repositories.receipt import (
    CONFIG_PATH,
    MANAGED_PATH,
    RECEIPT_PATH,
    SYNC_COMMAND,
    AssetRecord,
    FileRecord,
    OverrideRecord,
    Receipt,
    SeededRecord,
    Selection,
    ToolRecord,
)
from devkit_dist.features.project.services.presentation import language_notices, resolve_language

TOOL_PACKAGE = "devkit-dist"
EDITED_FILES = "managed files were edited"
UNOWNED_FILE_FIX = f"Move each unowned file out of the way (or delete it), then run `{SYNC_COMMAND}`"

Changes = dict[str, Content | None]

# Per guidance block conflict state (``modified``, ``unowned``): the message, fix and what to report.
BLOCK_CONFLICTS: Mapping[str, tuple[str, str, str]] = MappingProxyType(
    {
        "modified": (
            f"user-modified guidance block: {AGENTS_FILE}",
            "Move any text to keep outside the devkit block markers, then delete the block with its markers"
            f" (sync writes it again) or restore it from the commit that last wrote it, and run `{SYNC_COMMAND}`",
            "Whether to discard the edit inside the devkit block markers",
        ),
        "unowned": (
            f"unowned guidance block already exists: {AGENTS_FILE}",
            f"Remove the devkit block markers from {AGENTS_FILE}, then run `{SYNC_COMMAND}`",
            f"Whether to remove the devkit block markers that {AGENTS_FILE} already has, so sync can write its own",
        ),
    }
)


def tool_identity() -> ToolRecord:
    """The running distributor, recorded in the receipt whenever it is written."""
    try:
        version = metadata.version(TOOL_PACKAGE)
    except metadata.PackageNotFoundError:
        version = "unknown"
    return ToolRecord(TOOL_PACKAGE, version)


def require_project_dir(root: Path) -> Path:
    """``root`` resolved; ``ArgumentError`` unless it is an existing directory that can be a devkit root
    (``require_devkit_root``)."""
    root = root.resolve()
    if not root.is_dir():
        raise ArgumentError(
            f"target must be an existing directory: {root}",
            target_files=["--workspace-root"],
            fix="Pass an existing project directory",
        )
    return require_devkit_root(root)


def asset_selectors(names: list[str], assets: Iterable[AssetRecord]) -> list[str]:
    """``bundle:asset`` of each overridable asset that deploys one of ``names`` (generated assets have none)."""
    owners = {
        path: f"{asset.bundle}:{asset.id}"
        for asset in assets
        if not asset.bundle.startswith("_")
        for path in asset.paths
    }
    return sorted({owners[name] for name in names if name in owners})


def edited_files_fix(names: list[str], selectors: list[str]) -> tuple[str, list[str], str]:
    """The ``fix``, ``[DETAIL]`` lines and question of managed files edited by hand.

    Keeping the edits means overriding the assets that deploy them (``selectors``): that is the fix, and discarding
    them the detail. Files no overridable asset deploys can only be restored.
    """
    files = ", ".join(names)
    discard = f"delete {files}, then run `{SYNC_COMMAND}`"
    if not selectors:
        return discard[0].upper() + discard[1:], [], f"Whether to discard the edits to {files}"
    creates = "; ".join(f"`{devkit_command('override create ' + selector)}`" for selector in selectors)
    return (
        f"Move {files} out of the project, run {creates}, then copy the edits into the override files",
        [f"To discard the edits instead: {discard}"],
        f"Whether to keep the edits to {files} (as project overrides) or discard them",
    )


def edited_files_error(
    message: str, names: list[str], assets: Iterable[AssetRecord], *, exit_code: ExitCode | None = None
) -> ConflictError:
    """The conflict of managed files edited by hand (content or execute bit) that devkit will not overwrite;
    ``assets`` are the records that deploy them."""
    fix, details, report = edited_files_fix(names, asset_selectors(names, assets))
    return ConflictError(message, *details, target_files=names, what_to_report=report, fix=fix, exit_code=exit_code)


def guidance_block_error(state: str, *, exit_code: ExitCode | None = None) -> ConflictError:
    """The ``SYNC_CONFLICT`` a sync raises for a ``modified`` or ``unowned`` root ``AGENTS.md`` block."""
    message, fix, report = BLOCK_CONFLICTS[state]
    return ConflictError(message, target_files=[AGENTS_FILE], fix=fix, what_to_report=report, exit_code=exit_code)


def stray_managed_files(root: Path, owned: set[str], managed_root: str = MANAGED_PATH) -> list[str]:
    """Files under the managed root that neither the receipt nor the desired inventory owns.

    The managed root is a regenerated cache; a file placed there by hand is
    never deployed, never removed, and may be picked up by consumers that scan
    the directory (such as rule loading). It is reported, not deleted.
    Python bytecode caches (``__pycache__``) are not reported: nothing reads them as content.
    """
    managed = root / managed_root
    if not managed.is_dir():
        return []
    stray = []
    for path in sorted(managed.rglob("*")):
        if path.is_symlink() or not path.is_file() or "__pycache__" in path.relative_to(managed).parts:
            continue
        rel = path.relative_to(root).as_posix()
        if rel not in owned:
            stray.append(rel)
    return stray


def _resolve_selection(
    installed: list[InstalledBundle],
    config: ProjectConfig,
    previous: Receipt | None,
    agents: list[str] | None,
    presets: dict[str, list[str]] | None,
    deselect: list[str] | tuple[str, ...],
) -> Selection:
    """The configuration's selection with the one-run ``agents``, ``presets`` and ``deselect`` layered over it."""
    active = {**effective_selection(installed, config, previous), **(presets or {})}
    for name in deselect:
        active.pop(name, None)
    # A selected bundle that failed to load stops the sync, as does a deployed one whose package no longer loads.
    unusable_notices(installed, active)
    missing = sorted(set(active) - {item.bundle.name for item in installed})
    if missing:
        # A bundle selected only by the receipt is deployed, so a sync would delete its committed files.
        deployed = [name for name in missing if name not in config.presets and name not in (presets or {})]
        raise missing_selection_error(missing, deployed)
    return Selection(
        tuple(sorted(set(agents)) if agents is not None else config.agents),
        MappingProxyType({name: tuple(sorted(set(values))) for name, values in sorted(active.items())}),
    )


def _refuse_override_drift(drift: list[Drift]) -> None:
    """``override_drift = "block"``: refuse the sync while an override hides upstream changes."""
    if drift:
        raise drift_advisory(((item.bundle, item.asset, item.path) for item in drift), blocked=True)


@dataclass
class Conflicts:
    """Everything a sync would overwrite without owning it, raised together as one ``SYNC_CONFLICT``."""

    edited: list[str] = field(default_factory=list)
    unowned: list[str] = field(default_factory=list)
    # ``"modified"`` or ``"unowned"`` when the root ``AGENTS.md`` block is in conflict.
    block: str | None = None

    def check(self, assets: Iterable[AssetRecord]) -> None:
        """Raise the ``ConflictError`` naming every conflicting path; nothing to do without one. ``assets`` are the
        records that deploy the edited files."""
        parts: list[tuple[str, str, str]] = []  # (message, fix, what to report)
        details: list[str] = []
        if self.edited:
            fix, details, report = edited_files_fix(self.edited, asset_selectors(self.edited, assets))
            parts.append((f"{EDITED_FILES}: {', '.join(self.edited)}", fix, report))
        if self.unowned:
            names = ", ".join(self.unowned)
            parts.append(
                (
                    f"unowned destinations already exist: {names}",
                    UNOWNED_FILE_FIX,
                    f"Whether {names} may be replaced by the bundle's files; devkit does not overwrite files it"
                    " does not own",
                )
            )
        if self.block is not None:
            parts.append(BLOCK_CONFLICTS[self.block])
        if parts:
            raise ConflictError(
                "; ".join(message for message, _, _ in parts),
                *details,
                target_files=[*self.edited, *self.unowned, *([AGENTS_FILE] if self.block else [])],
                fix="; ".join(fix for _, fix, _ in parts),
                what_to_report="; ".join(report for _, _, report in parts),
            )


def plan_managed_files(
    root: Path,
    old_files: dict[str, FileRecord],
    deployed: dict[str, FileRecord],
    desired: dict[str, Content],
    changes: Changes,
    actions: list[Action],
    conflicts: Conflicts,
    layout: Layout = WORKSPACE_LAYOUT,
) -> list[AdvisoryError]:
    """Add every managed-file change; return an ``ORPHAN_LEFT`` notice per orphan.

    A file is devkit's own when it matches its receipt signature or the one
    this clone's last sync left (``deployed``): a pull can move the committed
    receipt while the Git-ignored file stays as that sync wrote it. A file
    already identical to the desired content (bytes and execute bit) needs no
    write and is never a conflict. Any other recorded file was edited by hand:
    a conflict while it is still desired, an orphan (left on disk, dropped from
    the receipt, reported) once it is not. A file that exists without being
    owned is never overwritten: one identical to the desired content is adopted
    into the receipt without a write, any other is a conflict. A file only the
    local record knows and nothing desires any more is removed while it is
    unchanged.
    """
    orphans: list[AdvisoryError] = []
    for name in sorted(old_files.keys() | desired.keys() | deployed.keys()):
        after = desired.get(name)
        # A directory where a file goes reads as absent: ``require_writable`` admits it only when this sync empties it.
        current = None if after is not None and directory_at(root, name, layout) else snapshot(root, name)
        if current is not None and not same_content(current, after):
            records = [record for record in (old_files.get(name), deployed.get(name)) if record is not None]
            if not records:
                conflicts.unowned.append(name)
                continue
            if all(signature(current) != (record.sha256, record.mode) for record in records):
                if after is not None:
                    conflicts.edited.append(name)
                elif name in old_files:
                    orphans.append(
                        OrphanLeftNotice(
                            f"left modified file in place: {name} (no longer managed)",
                            target_files=[name],
                            what_to_report=f"Whether to delete {name}; devkit never deletes an edited file",
                        )
                    )
                continue
        if not same_content(current, after):
            changes[name] = after
            action = "remove" if after is None else ("create" if current is None else "update")
            actions.append(Action(name, action))
    return orphans


def block_conflict(
    existing: str, recorded: str | None, desired: str | None, plain: Callable[[], str | None] | None = None
) -> str | None:
    """The ``BLOCK_CONFLICTS`` state a sync raises for the guidance block ``existing``; ``None`` when there is none.

    ``"modified"``: the block's digest differs from the receipt's ``recorded``
    one and the block is neither ``desired``, the block the sync writes, nor
    ``plain()``, the block a plain sync of the configuration's own selection
    writes (a merge can bring a devkit-written block without its digest when
    the receipt is Git-ignored). ``plain`` runs only when both other checks
    fail. ``"unowned"``: the receipt records no block and ``existing`` is not
    exactly ``desired``; that one is adopted. ``None`` for ``desired`` or from
    ``plain`` (the sync could not be planned) decides nothing.
    """
    if recorded is not None:
        if guidance_block.digest(existing) == recorded:
            return None
        block = guidance_block.normalize(existing)
        if block == desired or (plain is not None and block == plain()):
            return None
        return "modified"
    if desired is None or guidance_block.normalize(existing) == desired:
        return None
    return "unowned"


def _subagent_policy(
    root: Path, installed: list[InstalledBundle], selection: Selection, *, effective: bool
) -> SubagentPolicy:
    policy = read_config(root, effective=effective).subagents
    validate_role_overrides(policy, installed, set(selection.presets), unusable=unusable_bundles(installed))
    return policy


@dataclass(frozen=True)
class _InventoryInputs:
    """What the configuration contributes to an inventory plan, canonical or with the local configuration."""

    variables: dict[str, dict[str, Scalar]]
    subagents: SubagentPolicy
    language: str | None


def _inventory_inputs(
    root: Path,
    installed: list[InstalledBundle],
    selection: Selection,
    *,
    effective: bool = False,
) -> _InventoryInputs:
    return _InventoryInputs(
        read_config(root, effective=effective).variables,
        _subagent_policy(root, installed, selection, effective=effective),
        resolve_language(root, effective=effective).resolved,
    )


def _desired(
    root: Path,
    installed: list[InstalledBundle],
    selection: Selection,
    previous_overrides: dict[str, dict[str, OverrideRecord]],
    inputs: _InventoryInputs,
) -> Inventory:
    return desired_inventory(
        [item for item in installed if item.bundle.name in selection.presets],
        {name: list(values) for name, values in selection.presets.items()},
        list(selection.agents),
        root=root,
        previous_overrides=previous_overrides,
        variables=inputs.variables,
        subagents=inputs.subagents,
        language=inputs.language,
    )


def _plan_inventory(
    root: Path,
    installed: list[InstalledBundle],
    selection: Selection,
    previous_overrides: dict[str, dict[str, OverrideRecord]],
    *,
    effective: bool = False,
) -> Inventory:
    """What the selection deploys: the inventory of the selected bundles' assets."""
    inputs = _inventory_inputs(root, installed, selection, effective=effective)
    return _desired(root, installed, selection, previous_overrides, inputs)


def _render_block(selection: Selection, inventory: Inventory) -> str:
    """The guidance block a sync of ``selection`` writes."""
    return guidance_block.render(
        list(selection.presets),
        inventory.fragments(),
        context_bundles=sorted(inventory.context_bundles),
        context_exempt=bool(inventory.context_exempt),
    )


def planned_guidance_block(
    root: Path, installed: list[InstalledBundle], config: ProjectConfig, previous: Receipt | None
) -> str:
    """The guidance block a plain ``devkit sync`` would write now; raises what planning that sync raises."""
    selection = _resolve_selection(installed, config, previous, None, None, ())
    overrides = copy_overrides(previous.overrides) if previous else {}
    return _render_block(selection, _plan_inventory(root, installed, selection, overrides))


def _plain_block(
    root: Path, installed: list[InstalledBundle], config: ProjectConfig, previous: Receipt | None
) -> str | None:
    """``planned_guidance_block``, or ``None`` when that plan fails: a block then matches no plain sync."""
    try:
        return planned_guidance_block(root, installed, config, previous)
    except AdvisoryError:
        return None


def planned_subagent_changes(
    root: Path, installed: list[InstalledBundle], config: ProjectConfig, previous: Receipt
) -> list[str]:
    """Receipt-owned subagent projections changed by the desired shared model policy.

    Only the subagent assets of the selected bundles are planned: a subagent projection depends on its own source,
    the bundle's variables and the policy, never on the bundle's other assets, so the rest of a full sync plan would
    not change the answer, only its cost.
    """
    selection = _resolve_selection(installed, config, previous, None, None, ())
    inputs = _inventory_inputs(root, installed, selection)
    with_subagents = []
    for item in installed:
        if item.bundle.name not in selection.presets:
            continue
        subagents = tuple(asset for asset in item.bundle.assets if asset.kind == "subagent")
        if subagents:
            with_subagents.append(dataclasses.replace(item, bundle=dataclasses.replace(item.bundle, assets=subagents)))
    narrowed = dataclasses.replace(
        selection, presets={item.bundle.name: selection.presets[item.bundle.name] for item in with_subagents}
    )
    inventory = _desired(root, with_subagents, narrowed, copy_overrides(previous.overrides), inputs)
    prefixes = tuple(f"{directory}/" for directory in SUBAGENT_DIRS.values())
    names = {name for name in inventory.files if name.startswith(prefixes)}
    names.update(name for name in previous.file_records if name.startswith(prefixes))
    changed = []
    for name in sorted(names):
        desired = inventory.files.get(name)
        recorded = previous.file_records.get(name)
        if desired is None or recorded is None or signature(desired) != (recorded.sha256, recorded.mode):
            changed.append(name)
    return changed


def _plan_guidance_block(
    root: Path,
    changes: Changes,
    actions: list[Action],
    conflicts: Conflicts,
    recorded: str | None,
    desired: str,
    *,
    enabled: bool,
    plain: Callable[[], str | None] | None = None,
) -> tuple[str | None, list[AdvisoryError]]:
    """Add the root ``AGENTS.md`` change for the managed block (``desired``); return the hash to record and any notice.

    The block is owned like a managed file: a hand edit (digest differs from
    the receipt) is a conflict, a removed block is written again, and the bytes
    outside the markers are never touched. Markers the receipt does not know
    are a conflict, unless the block is exactly the one sync writes: that one
    is adopted (``block_conflict``), as is a recorded block whose digest differs
    but whose content is ``desired`` or ``plain()``. With ``enabled`` off the receipt stops recording the block: one
    whose digest still matches is removed, an edited one is left in place with
    an ``ORPHAN_LEFT`` warning; a project that never had the block is not read
    at all.
    """
    if not enabled and recorded is None:
        return None, []
    if (root / AGENTS_FILE).is_symlink():
        if not enabled:
            return None, []
        raise UnsafeWorkspaceError(
            f"{AGENTS_FILE} is a symlink; devkit writes its guidance block only into a regular root {AGENTS_FILE}",
            target_files=[AGENTS_FILE],
            fix=f"Make {AGENTS_FILE} the regular file (and point CLAUDE.md or other names at it),"
            " or set guidance_block = false in .devkit/config.toml",
        )
    current = snapshot(root, AGENTS_FILE)
    text = guidance_block.decode(current.data if current else None)
    existing = guidance_block.extract(text)
    mode = current.mode if current else 0o644
    if not enabled:
        if existing is None or text is None:
            return None, []
        if guidance_block.digest(existing) != recorded:
            return None, [
                OrphanLeftNotice(
                    f"left modified guidance block in place: {AGENTS_FILE} (guidance_block = false)",
                    target_files=[AGENTS_FILE],
                    what_to_report=f"Whether to delete the devkit block from {AGENTS_FILE};"
                    " devkit never removes an edited block",
                )
            ]
        remainder = guidance_block.strip(text)
        changes[AGENTS_FILE] = None if remainder is None else Content(remainder.encode("utf-8"), mode)
        actions.append(Action(AGENTS_FILE, "remove" if remainder is None else "update"))
        return None, []
    if existing is not None:
        conflicts.block = block_conflict(existing, recorded, desired, plain)
    if existing is None or guidance_block.normalize(existing) != desired:
        changes[AGENTS_FILE] = Content(guidance_block.compose(text, desired).encode("utf-8"), mode)
        actions.append(Action(AGENTS_FILE, "create" if current is None else "update"))
    return guidance_block.digest(desired), []


_ARCHITECTURE = PurePosixPath("docs/system/architecture")
_CHAPTER = re.compile(r"ARCH-[0-9]+(?:-[0-9]+)*(?=-|$)")


def _project_chapters(root: Path) -> set[str]:
    """Recognize direct project chapters after docs layout preflight has checked the directory."""
    chapters: set[str] = set()
    for path in (root / _ARCHITECTURE).glob("*.md"):
        if path.is_symlink() or not path.is_file():
            continue
        if match := _CHAPTER.match(path.stem):
            chapters.add(match.group())
        try:
            header = frontmatter.parse(path.read_text(encoding="utf-8")).data
        except (FrontmatterError, UnicodeError, OSError):
            continue
        identifier = header.get("id") if header else None
        if isinstance(identifier, str) and (match := _CHAPTER.match(identifier)):
            chapters.add(match.group())
    return chapters


def _plan_seeds(
    root: Path,
    seeds: dict[str, Seed],
    recorded: set[str],
    changes: Changes,
    actions: list[Action],
    *,
    locked: bool,
) -> tuple[SeededRecord, ...]:
    """Add the seeded files that do not exist yet; return the receipt's ``seeded`` record.

    A seeded file is written only when its destination is absent. Afterwards it
    is project-owned: never compared, updated, removed or hash-checked. The
    record tracks only its origin and path. A path the
    previous receipt records as seeded (``recorded``) is only tested for
    presence, so whatever the project put there (a symlink, a directory) is
    left alone; one the project deleted is seeded again unless an equivalent
    project architecture chapter exists. This also excludes writes under
    ``locked``, which never writes a seeded file and leaves a missing one
    missing, and below a directory the project replaced by a symlink, where it
    stays missing. A path seeded for the first time must be absent or a regular file.
    """
    if any(seed.bundle == "docs" and seed.asset == "docs-skeleton" for seed in seeds.values()):
        _require_docs_layout(root)
    chapters: set[str] | None = None
    records = []
    for dest, seed in sorted(seeds.items()):
        protected = dest in recorded and (locked or occupied(root, dest) or _linked_parent(root, dest))
        records.append(SeededRecord(seed.bundle, seed.asset, dest))
        if protected or project_path(root, dest).exists():
            continue
        path = PurePosixPath(dest)
        if (
            seed.bundle == "docs"
            and seed.asset == "docs-skeleton"
            and path.parent == _ARCHITECTURE
            and path.suffix == ".md"
            and (chapter := _CHAPTER.match(path.stem))
        ):
            if chapters is None:
                chapters = _project_chapters(root)
            if chapter.group() in chapters:
                continue
        changes[dest] = seed.content
        actions.append(Action(dest, "seed"))
    return tuple(records)


def _require_docs_layout(root: Path) -> None:
    try:
        check_docs_root(root / "docs")
    except (ConfigError, OSError) as exc:
        raise ConflictError(
            f"Cannot install documentation in docs/: {exc}",
            target_files=["docs", ".devkit/config.toml"],
            fix="Move old files manually to grouped paths without overwriting, then retry sync",
        ) from exc


def _plan_area_guides(root: Path, inventory: Inventory, changes: Changes, actions: list[Action]) -> None:
    """Project only the six fixed guides. The receipt never authorizes project file replacement."""
    asset = next((a for a in inventory.assets if (a.bundle, a.id) == ("docs", "area-guides")), None)
    if asset is None:
        return
    sources = {path: f"{MANAGED_PATH}/docs/guides/{path.removeprefix('docs/')}" for path in GUIDE_PATHS}
    if (
        asset.kind != "document"
        or set(asset.paths) != set(sources.values())
        or "area-guides" in inventory.overrides.get("docs", {})
    ):
        raise ConflictError(
            "docs:area-guides must provide exactly the six fixed README files without overrides",
            target_files=[".devkit/overrides/docs/guides"],
            fix="Preserve project notes in adjacent LOCAL.md files, remove guide overrides and verify the docs bundle",
        )
    _require_docs_layout(root)
    reserved = [PurePosixPath(path.casefold()) for path in GUIDE_PATHS]
    collisions = []
    for path in inventory.seeds:
        seed = PurePosixPath(path.casefold())
        if any(seed.is_relative_to(guide) or guide.is_relative_to(seed) for guide in reserved):
            collisions.append(path)
    if collisions:
        raise ConflictError(
            "Seed targets overlap fixed docs guides",
            target_files=collisions,
            fix="Remove the conflicting seed selection and keep project notes in adjacent LOCAL.md files",
        )
    conflicts = []
    for path, source in sources.items():
        body = inventory.files[source].data
        desired = render_guide(path, body)
        try:
            current = snapshot(root, path)
        except (UnsafeWorkspaceError, OSError):
            conflicts.append(path)
            continue
        if current is not None:
            if current.data == desired:
                continue
            if current.data != body and not is_managed_guide(path, current.data):
                conflicts.append(path)
                continue
        changes[path] = Content(desired, 0o644)
        actions.append(Action(path, "create" if current is None else "update"))
    if conflicts:
        raise ConflictError(
            "Fixed docs guides contain local changes or unsafe paths",
            *conflicts,
            target_files=conflicts,
            fix="Merge notes into sibling LOCAL.md files, move original READMEs aside and rerun uv run devkit sync",
        )


def _linked_parent(root: Path, name: str) -> bool:
    """Whether a directory above ``name`` is a symlink (the project's own content, never followed)."""
    path = root
    for part in PurePosixPath(name).parts[:-1]:
        path /= part
        if path.is_symlink():
            return True
    return False


def _plan_devkit_gitignore(root: Path, changes: Changes, actions: list[Action]) -> None:
    """Preserve project rules and manage only the local-configuration entry.

    The file is project-owned and kept as bytes, so any encoding survives the appended line.
    """
    before = snapshot(root, DEVKIT_GITIGNORE)
    data = before.data if before else DEVKIT_GITIGNORE_TEXT.encode()
    added = b"/config.local.toml" not in data.splitlines()
    if added:
        data += (b"" if data.endswith(b"\n") else b"\n") + b"/config.local.toml\n"
    if before is None or added:
        changes[DEVKIT_GITIGNORE] = Content(data, before.mode if before else 0o644)
        actions.append(Action(DEVKIT_GITIGNORE, "update" if before else "seed"))
    local_render.require_ignored(root, LOCAL_CONFIG_PATH, planned_ignore=added)


def _carried_overrides(
    root: Path,
    installed: list[InstalledBundle],
    previous: Receipt | None,
    tracked: dict[str, dict[str, OverrideRecord]],
) -> dict[str, dict[str, OverrideRecord]]:
    """``tracked`` plus the previous records of assets this sync does not deploy whose override files remain.

    Keeping the baseline means drift that happens while an asset is not
    deployed (its bundle deselected, its preset narrowed) is still reported
    when it is selected again. The record of an asset whose bundle is no longer
    installed, which its bundle no longer has, or which moved to another path
    (``moved``, as a kind change does), is kept while files remain under its own
    override path (``record_overridden``). A record of an undeployed asset with
    override files at its current path takes the asset's current kind and path:
    those files apply when the asset is deployed again.
    """
    overrides = copy_overrides(tracked)
    if previous is None:
        return overrides
    bundles = {item.bundle.name: item.bundle for item in installed}
    for name, records in previous.overrides.items():
        bundle = bundles.get(name)
        for asset_id, record in records.items():
            if asset_id in tracked.get(name, {}):
                continue
            asset = bundle.asset(asset_id) if bundle is not None else None
            if bundle is not None and asset is not None and overridden_files(root, bundle, asset):
                present = True
                if moved(bundle, asset, record) or record.kind != asset.kind:
                    record = dataclasses.replace(record, kind=asset.kind, relative_path=primary_path(bundle, asset))
            elif bundle is not None and asset is not None and not moved(bundle, asset, record):
                present = False
            else:
                present = record_overridden(root, name, record)
            if present:
                overrides.setdefault(name, {})[asset_id] = record
    return overrides


def _orphaned_notices(
    installed: list[InstalledBundle], overrides: dict[str, dict[str, OverrideRecord]]
) -> list[AdvisoryError]:
    """``OVERRIDE_ORPHANED`` for the carried records no installed bundle ships an asset for at the recorded path, when
    there are any; a bundle
    that cannot be loaded is left out (its assets are unknown, and its own warning names it)."""
    bundles = {item.bundle.name: item.bundle for item in installed}
    orphans = orphaned_overrides(bundles, overrides, skip=unusable_bundles(installed).keys())
    return [orphaned_advisory(orphans, bundles)] if orphans else []


def _build_receipt(
    selection: Selection,
    inventory: Inventory,
    overrides: dict[str, dict[str, OverrideRecord]],
    seeded: tuple[SeededRecord, ...],
    block_hash: str | None,
) -> Receipt:
    def record(content: Content) -> FileRecord:
        return FileRecord(*signature(content))

    return Receipt(
        schema=1,
        packages=tuple(inventory.packages),
        selection=selection,
        asset_records=tuple(inventory.assets),
        file_records=MappingProxyType({name: record(content) for name, content in sorted(inventory.files.items())}),
        tool=tool_identity(),
        overrides=MappingProxyType(
            {bundle: MappingProxyType(records) for bundle, records in sorted(overrides.items())}
        ),
        seeded=seeded,
        guidance_block=block_hash,
        host_hooks=tuple(inventory.host_hooks),
    )


def _plan_receipt(
    previous: Receipt | None, receipt: Receipt, changes: Changes, actions: list[Action]
) -> list[AdvisoryError]:
    """Add the receipt write when anything else changes or the receipt carries a retired key; notice a tool change."""
    if (
        previous is not None
        and not previous.legacy_keys
        and without_tool(receipt) == without_tool(previous)
        and (not changes or receipt.tool == previous.tool)
    ):
        # The writing tool's version alone is not a change: a no-op keeps the exact receipt bytes;
        # a sync that writes anything else records the running version.
        return []
    changes[RECEIPT_PATH] = receipt_content(receipt)
    actions.append(Action(RECEIPT_PATH, "update" if previous else "create"))
    before, after = previous.tool if previous is not None else None, receipt.tool
    if before is None or after is None or before == after:
        return []
    # The package is named on both sides when it changed (``devkit-agt 0.1.1 -> devkit-dist 0.1.1``).
    running = after.version if after.package == before.package else f"{after.package} {after.version}"
    return [
        ToolVersionChangedNotice(
            f"{before.package} {before.version} -> {running}: the receipt now records the running version"
        )
    ]


def without_tool(receipt: Receipt) -> dict[str, object]:
    value = receipt_json(receipt)
    value.pop("tool", None)
    return value


def _restores(item: Action, recorded: Mapping[str, FileRecord], deployed: Mapping[str, FileRecord]) -> bool:
    """Whether a planned write only brings a Git-ignored copy back to the committed receipt (``recorded``).

    With the receipt unchanged, a ``create`` of a recorded path writes the
    missing file as recorded, and an ``update`` of one replaces the copy this
    clone's last sync left (``deployed``) after a pull moved the receipt: any
    other content there is a conflict before this point. A ``remove`` of a path
    only ``deployed`` knows deletes such an unchanged copy of a file the
    receipt no longer records.
    """
    if item.action == "create":
        return item.path in recorded
    if item.action == "update":
        return item.path in recorded and item.path in deployed
    return item.action == "remove" and item.path not in recorded and item.path in deployed


def _restores_only(
    previous: Receipt | None, receipt: Receipt, actions: list[Action], deployed: Mapping[str, FileRecord]
) -> bool:
    """Whether the sync only restores files to what the committed receipt records (``--locked``).

    The receipt must be unchanged (the writing tool's version aside), so each
    written file gets the recorded signature, and every action must be a
    restore (``_restores``); anything else (a seed, the guidance block,
    ``.devkit/.gitignore``, a new receipt, dropping a retired receipt key) changes committed state.
    """
    return (
        previous is not None
        and not previous.legacy_keys
        and without_tool(receipt) == without_tool(previous)
        and all(
            _restores(item, previous.file_records, deployed)
            or (
                item.action == "create"
                and item.path == CodexAdapter.config_path
                and any(record.host == CodexAdapter.name for record in previous.host_hooks)
            )
            for item in actions
        )
    )


STALE_DETAILS = 20  # planned writes listed in a RECEIPT_STALE refusal


def _receipt_stale(
    previous: Receipt | None, receipt: Receipt, actions: list[Action], deployed: Mapping[str, FileRecord]
) -> ReceiptStaleError:
    """The ``--locked`` refusal: why the committed state is out of date, and what a plain sync would write.

    ``target_files`` names only committed state: the receipt when it would change, and the planned paths that
    neither receipt nor this clone's ``deployed`` record knows as a managed or projected file (the root
    ``AGENTS.md``, seeded files, ``.devkit/.gitignore``). Managed and projected files are listed in the details
    with the other planned writes: committed state first, then the other changes, then the restores ``--locked``
    would have made, so the cap never hides the reason.
    """
    recorded = previous.file_records if previous is not None else {}
    unrecorded = [
        item.path
        for item in actions
        if item.path not in recorded and item.path not in receipt.file_records and item.path not in deployed
    ]
    if previous is None:
        reason, targets = "there is no committed receipt to restore from", [RECEIPT_PATH, *unrecorded]
    elif without_tool(receipt) != without_tool(previous):
        reason, targets = "the installed bundles no longer match the committed receipt", [RECEIPT_PATH, *unrecorded]
    else:
        reason, targets = "committed files no longer match the receipt", unrecorded
    committed = set(unrecorded)
    ordered = sorted(
        actions,
        key=lambda item: 0 if item.path in committed else 2 if _restores(item, recorded, deployed) else 1,
    )
    planned = [f"would {item.action} {item.path}" for item in ordered[:STALE_DETAILS]]
    if len(actions) > STALE_DETAILS:
        planned.append(f"and {len(actions) - STALE_DETAILS} more (`{devkit_command('sync --dry-run')}` lists them all)")
    return ReceiptStaleError(
        f"{reason}; devkit sync --locked only restores what the receipt records, so it wrote nothing",
        *planned,
        target_files=targets,
        what_to_report=(
            f"Whether to run `{SYNC_COMMAND}` and commit what it changes: {reason}"
            " (a bundle source, the lock or the selection changed without the receipt it produces)"
        ),
    )


def _sync_result(
    root: Path,
    installed: list[InstalledBundle],
    selection: Selection,
    inventory: Inventory,
    owned: set[str],
    actions: list[Action],
    notices: list[AdvisoryError],
    *,
    opted_out: frozenset[str],
    seen: frozenset[str],
    auto_selected: list[InstalledBundle],
    dry_run: bool,
    locked: bool = False,
) -> SyncResult:
    stray = stray_managed_files(root, owned)
    unselected = [
        Unselected(
            item.bundle.name,
            item.package,
            item.bundle.preset_names,
            item.bundle.default_preset,
            opted_out=item.bundle.name in opted_out,
        )
        for item in installed
        if item.bundle.name not in selection.presets
    ]
    return SyncResult(
        dry_run=dry_run,
        selection=selection,
        packages=list(inventory.packages),
        assets=list(inventory.assets),
        actions=actions,
        drift=list(inventory.drift),
        stray=stray,
        unprojected=list(inventory.unprojected),
        unselected=unselected,
        notices=[
            *_state_notices(list(inventory.drift), stray),
            *notices,
            # ``--locked`` restores a committed selection, so what it leaves unselected was decided: never announced.
            *_selection_notices(
                inventory, [] if locked else [item for item in unselected if item.bundle not in seen], auto_selected
            ),
        ],
    )


def _state_notices(drift: list[Drift], stray: list[str]) -> list[AdvisoryError]:
    """Warnings about the workspace the sync leaves: overrides behind upstream, unmanaged files in the managed root."""
    notices: list[AdvisoryError] = []
    if drift:
        notices.append(drift_advisory(((item.bundle, item.asset, item.path) for item in drift), blocked=False))
    if stray:
        notices.append(
            StrayFilesNotice(f"unmanaged files under .devkit/managed/: {', '.join(stray)}", target_files=stray)
        )
    return notices


def _new_auto_selected(
    installed: list[InstalledBundle],
    config: ProjectConfig,
    previous: Receipt | None,
    selection: Selection,
    presets: dict[str, list[str]],
) -> list[InstalledBundle]:
    """Auto-selected bundles of packages other than devkit that this sync deploys by default and the receipt lacks."""
    defaults = default_selection(installed, config)
    recorded = previous.selection.presets if previous is not None else {}
    return [
        item
        for item in installed
        if not item.builtin
        and item.bundle.name in defaults
        and item.bundle.name in selection.presets
        and item.bundle.name not in presets
        and item.bundle.name not in recorded
    ]


def _selection_notices(
    inventory: Inventory, new: list[Unselected], auto_selected: list[InstalledBundle]
) -> list[AdvisoryError]:
    """Notices about the selection: skills and subagents without a variant for a selected agent, bundles of other
    packages deployed by default for the first time, and installed bundles the project has not decided about (neither
    selected nor opted out) that this clone has not been told about yet."""
    notices: list[AdvisoryError] = []
    if inventory.unprojected:
        items = [f"{item.bundle}:{item.asset} ({item.agent})" for item in inventory.unprojected]
        notices.append(
            UnprojectedNotice(
                f"skills and subagents without a variant for a selected agent were not projected: {', '.join(items)}",
                "the bundle can add the variant (or, for a subagent, ship a role contract); "
                "the project can narrow `agents` in .devkit/config.toml",
            )
        )
    if auto_selected:
        names = [item.bundle.name for item in auto_selected]
        notices.append(
            BundleAutoSelectedNotice(
                f"installed bundles deployed with their default preset: {', '.join(names)}",
                *(
                    f"{item.bundle.name}  (package {item.package}; preset {item.bundle.default_preset}; "
                    f"opt out: {devkit_command('remove ' + item.bundle.name)})"
                    for item in auto_selected
                ),
                fix=devkit_command(f"remove {names[0]}" if len(names) == 1 else "list"),
            )
        )
    undecided = [item for item in new if not item.opted_out]
    if undecided:
        names = [item.bundle for item in undecided]
        notices.append(
            BundleUnselectedNotice(
                f"installed bundles not selected yet: {', '.join(names)}",
                *(_add_command(item) for item in undecided),
                fix=devkit_command(f"add {names[0]}" if len(names) == 1 else "list"),
            )
        )
    return notices


def _add_command(item: Unselected) -> str:
    presets = ", ".join(item.presets) or "-"
    return f"{devkit_command('add ' + item.bundle)}  (package {item.package}; presets {presets}; default {item.default_preset or '-'})"


def _read_transient(root: Path, name: str) -> object:
    """The JSON value of the transient record ``name`` (``SEEN_BUNDLES``, ``DEPLOYED``); ``None`` when it is missing
    or unreadable. Each caller takes only the well-formed parts of the value."""
    path = checked_path(root, name)
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        return None


def _read_seen_bundles(root: Path) -> frozenset[str]:
    """The installed bundles this clone was already told about; a missing or unreadable record means none."""
    data = _read_transient(root, SEEN_BUNDLES)
    names = data.get("bundles") if isinstance(data, dict) else None
    return frozenset(name for name in names if isinstance(name, str)) if isinstance(names, list) else frozenset()


def _record_seen_bundles(root: Path, installed: list[InstalledBundle], seen: frozenset[str]) -> None:
    """Remember the installed bundles, so ``BUNDLE_UNSELECTED`` reports a bundle once, when it appears."""
    names = sorted({item.bundle.name for item in installed})
    if set(names) != seen:
        data = json.dumps({"bundles": names}, indent=2) + "\n"
        atomic_write(root, SEEN_BUNDLES, Content(data.encode("utf-8"), 0o644))


def read_deployed(root: Path, layout: Layout = WORKSPACE_LAYOUT) -> dict[str, FileRecord]:
    """The signatures this clone's last sync left (``DEPLOYED``); a missing or unreadable record means none.

    Only paths the receipt may own are taken, so the record can never name a file outside devkit's destinations.
    """
    data = _read_transient(root, layout.deployed)
    files = data.get("files") if isinstance(data, dict) else None
    if not isinstance(files, dict):
        return {}
    deployed: dict[str, FileRecord] = {}
    for name, record in files.items():
        if (
            not isinstance(name, str)
            or not isinstance(record, dict)
            or owned_prefix(name, layout) is None
            or name in layout.metadata
        ):
            continue
        sha, mode = record.get("sha256"), record.get("mode")
        if isinstance(sha, str) and isinstance(mode, int) and not isinstance(mode, bool):
            deployed[name] = FileRecord(sha, mode)
    return deployed


def _deployed_personal(root: Path, deployed: Mapping[str, FileRecord], canonical: Mapping[str, FileRecord]) -> set[str]:
    """Personal provenance survives loss of the render ledger; unknown provenance fails closed."""
    data = _read_transient(root, DEPLOYED)
    personal = data.get("personal") if isinstance(data, dict) else None
    if isinstance(personal, list) and all(isinstance(name, str) for name in personal):
        return set(personal) & deployed.keys()
    return {name for name in canonical if name in deployed and deployed[name] != canonical[name]}


def record_deployed(
    root: Path,
    files: Mapping[str, FileRecord],
    recorded: dict[str, FileRecord],
    personal: set[str],
    layout: Layout = WORKSPACE_LAYOUT,
) -> None:
    """Remember actual signatures and personal provenance, including an explicit empty set."""
    data = {
        "files": {name: {"sha256": r.sha256, "mode": r.mode} for name, r in sorted(files.items())},
        "personal": sorted(personal),
    }
    content = json_content(data)
    if dict(files) != recorded or snapshot(root, layout.deployed) != content:
        atomic_write(root, layout.deployed, content)


# A sync creates, moves or removes no repository, so where each one is holds for the whole run.
@repository_facts()
def sync_project(
    root: Path,
    installed: list[InstalledBundle],
    *,
    agents: list[str] | None = None,
    presets: dict[str, list[str]] | None = None,
    deselect: list[str] | tuple[str, ...] = (),
    dry_run: bool = False,
    locked: bool = False,
    save: Callable[[], ConfigUpdate] | None = None,
    preview: bool = True,
) -> SyncResult:
    """Deploy the bundles selected in ``config.toml`` and the built-in bundles it does not opt out of.

    ``agents``, ``presets`` (per-bundle replacements) and ``deselect`` layer
    one-run selections over the configuration. ``save`` persists a selection
    instead: it renders the configuration edit under the project lock, from the
    configuration as it is then, so concurrent selection commands never lose
    an edit; the rendered edit is planned in memory and journaled with outputs,
    and post-sync extensions see the committed configuration. On ``dry_run`` the
    edit is rendered and listed, never written. ``locked`` keeps the committed state: the sync only
    restores the Git-ignored files to what the receipt records, or raises ``ReceiptStaleError``
    (``RECEIPT_STALE``) without writing anything. Post-sync extensions run after
    the project lock is released, except on a dry run, which runs the preview
    extensions instead unless ``preview`` is off (``sync --check``, a read-only
    gate whose answer must not depend on this checkout's hooks).
    """
    root = require_project_dir(root)
    # A dry run (``--dry-run``, ``--check``) writes nothing, so it reads under the shared lock like any reader.
    with project_lock(root, shared=dry_run):
        captured = local_render.inputs(root)
        update = save() if save is not None else None
        finish = commit_locked(
            root,
            installed,
            agents=agents,
            presets=presets,
            deselect=deselect,
            dry_run=dry_run,
            locked=locked,
            config_update=update,
            captured_inputs=captured,
        )
        result = finish()
    if update is not None:
        result.notices.extend(update.notices)
    if dry_run:
        if preview:
            result.notices.extend(run_post_sync_preview(root, result.to_dict()))
    else:
        result.notices.extend(run_post_sync(root, result.to_dict()))
    return result


def commit_locked(
    root: Path,
    installed: list[InstalledBundle],
    *,
    agents: list[str] | None = None,
    presets: dict[str, list[str]] | None = None,
    deselect: list[str] | tuple[str, ...] = (),
    dry_run: bool = False,
    locked: bool = False,
    rebaseline: tuple[str, str] | None = None,
    config_update: ConfigUpdate | None = None,
    captured_inputs: dict[str, bytes | None] | None = None,
) -> Callable[[], SyncResult]:
    """Plan a sync and, unless ``dry_run``, commit it; the caller holds the project lock. Runs no post-sync extension.

    Returns the step that follows the commit (recording the installed bundles,
    scanning for stray files, building the result). A failure there leaves the
    committed files in place, so a caller that undoes its own writes when the
    sync fails calls it outside that scope. ``rebaseline`` (``bundle, asset``)
    takes the current upstream as the baseline of that asset's override, for
    ``devkit override create``, which has just written the baseline copies.
    ``locked`` commits only when the sync restores files exactly as the receipt
    records them (``_restores_only``), without writing the receipt or a
    seeded file; otherwise it raises ``ReceiptStaleError`` before any write.
    A ``dry_run`` writes nothing, so the caller may hold the shared lock.
    """
    require_no_journal(root)
    captured = captured_inputs if captured_inputs is not None else local_render.inputs(root)
    local_render.unchanged(root, captured)
    config = disk_config = read_config(root, effective=False)
    if config_update is not None and config_update.text is not None:
        config = parse_config(tomllib.loads(config_update.text))
    previous = read_receipt(root)
    selection = _resolve_selection(installed, config, previous, agents, presets, deselect)
    auto_selected = _new_auto_selected(installed, config, previous, selection, presets or {})
    previous_overrides = copy_overrides(previous.overrides) if previous else {}
    if rebaseline is not None:
        previous_overrides.get(rebaseline[0], {}).pop(rebaseline[1], None)
    canonical_inputs = _inventory_inputs(root, installed, selection)
    inventory = _desired(root, installed, selection, previous_overrides, canonical_inputs)
    effective_inputs = _inventory_inputs(root, installed, selection, effective=True)
    # Planning is deterministic, so without local values that change an input the effective plan is the canonical one
    # (both are only read from here on). ``repr`` also tells ``True`` from ``1``, which render differently.
    effective = (
        inventory
        if repr(effective_inputs) == repr(canonical_inputs)
        else _desired(root, installed, selection, previous_overrides, effective_inputs)
    )
    personal = local_render.personal_files(inventory, effective)
    if config.override_drift == "block":
        _refuse_override_drift(inventory.drift)
    old_files = dict(previous.file_records) if previous else {}
    changes: Changes = {}
    actions: list[Action] = []
    conflicts = Conflicts()
    notices = unusable_notices(installed, selection.presets)
    notices.extend(language_notices(root))
    notices.extend(deprecated_table_notices(root))
    deployed = read_deployed(root)
    plan_host_hooks(root, previous.host_hooks if previous else (), inventory.host_hooks, changes, actions)
    notices.extend(plan_managed_files(root, old_files, deployed, effective.files, changes, actions, conflicts))
    recorded_seeds = {entry.path for entry in previous.seeded} if previous else set()
    seeded = _plan_seeds(root, inventory.seeds, recorded_seeds, changes, actions, locked=locked)
    _plan_area_guides(root, inventory, changes, actions)
    _plan_devkit_gitignore(root, changes, actions)
    fresh_ignore = not (root / DEVKIT_GITIGNORE).exists()
    prior_personal = (
        local_render.recorded_paths(root) | _deployed_personal(root, deployed, old_files)
    ) & old_files.keys()
    for name in set(personal) | (prior_personal & changes.keys()):
        local_render.require_ignored(root, name, planned_ignore=fresh_ignore and name.startswith(".devkit/managed/"))
    block_hash, block_notices = _plan_guidance_block(
        root,
        changes,
        actions,
        conflicts,
        previous.guidance_block if previous else None,
        _render_block(selection, inventory),
        enabled=config.guidance_block,
        plain=lambda: _plain_block(root, installed, disk_config, previous),
    )
    conflicts.check(effective.assets)
    # A file where a destination's directory must be stops the sync in planning, ``--dry-run`` included.
    require_writable(root, changes)
    notices.extend(block_notices)
    overrides = _carried_overrides(root, installed, previous, inventory.overrides)
    notices.extend(_orphaned_notices(installed, overrides))
    receipt = _build_receipt(selection, inventory, overrides, seeded, block_hash)
    notices.extend(engine_notices(receipt.asset_records))
    notices.extend(overlap_notices(receipt.file_records))
    if config_update is not None and config_update.text is not None:
        before = config_update.before
        written = Content(config_update.text.encode(), before.mode if before else 0o644)
        changes[CONFIG_PATH] = written
        if before is None or before.data != written.data:
            actions.append(Action(CONFIG_PATH, "update" if before else "create"))
    if not locked:
        # A personal-only update never rewrites the canonical receipt for the running tool version.
        personalized = set(personal) | prior_personal
        canonical_changes = {name: value for name, value in changes.items() if name not in personalized}
        receipt_changes: Changes = dict(canonical_changes)
        notices.extend(_plan_receipt(previous, receipt, receipt_changes, actions))
        if RECEIPT_PATH in receipt_changes:
            changes[RECEIPT_PATH] = receipt_changes[RECEIPT_PATH]
    pending_receipt = changes.get(RECEIPT_PATH)
    receipt_bytes = (
        pending_receipt.data
        if pending_receipt
        else ((root / RECEIPT_PATH).read_bytes() if previous is not None else receipt_content(receipt).data)
    )
    local_render.plan_ledger(root, personal, receipt_bytes, changes, actions)
    if local_render.LOCAL_RENDER in changes or (root / local_render.LOCAL_RENDER).exists():
        local_render.require_ignored(root, local_render.LOCAL_RENDER, planned_ignore=fresh_ignore)
    if locked:
        locked_actions = [a for a in actions if a.path != local_render.LOCAL_RENDER]
        tracked_changes = bool(changes) and git_toplevel(root) is not None and bool(tracked_paths(root, list(changes)))
        if tracked_changes or not _restores_only(previous, receipt, locked_actions, deployed):
            raise _receipt_stale(previous, receipt, actions, deployed)
    require_writable(root, changes)
    local_render.unchanged(root, captured)
    notices.extend(projection_git_notices(root, effective.files, old_files))
    seen = _read_seen_bundles(root)
    if not dry_run:
        apply_changes(root, changes)

    def finish() -> SyncResult:
        if not dry_run:
            _record_seen_bundles(root, installed, seen)
            record_deployed(
                root,
                {name: FileRecord(*signature(content)) for name, content in effective.files.items()},
                deployed,
                set(personal),
            )
        result = _sync_result(
            root,
            installed,
            selection,
            inventory,
            old_files.keys() | inventory.files.keys(),
            actions,
            notices,
            opted_out=config.opted_out,
            seen=seen,
            auto_selected=auto_selected,
            dry_run=dry_run,
            locked=locked,
        )
        return result

    return finish


class RecoverProject(BaseUseCase):
    """Execute the recover project application operation."""

    def execute(self, root: Path) -> int:
        """Roll back an interrupted synchronization; return the number of files restored."""
        root = require_project_dir(root)
        with project_lock(root):
            return recover_locked(root)
