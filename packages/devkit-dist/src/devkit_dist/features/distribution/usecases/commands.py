"""Application operations exposed to distribution command adapters."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from typing import Any

from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_dist.base.invocation import devkit_command
from devkit_dist.features.distribution.models.errors import OverrideRetainedNotice, SelectionError
from devkit_dist.features.distribution.models.layout import GLOBAL_LAYOUT
from devkit_dist.features.distribution.models.results import (
    ConfigurationReport,
    OverrideChange,
    OverrideDiff,
    OverrideStatus,
    SyncResult,
)
from devkit_dist.features.distribution.models.settings import global_command
from devkit_dist.features.distribution.repositories import home
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import (
    ConfigTemplateResult,
    effective_selection,
    merge_selection,
    prepare_config_update,
    preview_config_template,
    read_config,
    refresh_config_template,
    resolve_selection,
)
from devkit_dist.features.distribution.services.installation.discovery import (
    InstalledBundle,
    discover_bundles,
    unusable_bundles,
)
from devkit_dist.features.distribution.services.installation.global_scope import (
    global_advisories,
    prepare_global_config_update,
    read_global_config,
)
from devkit_dist.features.distribution.services.installation.plan import BundlePlan, plan_bundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.services.installation.transaction import project_lock
from devkit_dist.features.distribution.usecases.global_sync import (
    GlobalStatus,
    global_listing,
    global_status,
    recover_global,
    sync_global,
)
from devkit_dist.features.distribution.usecases.override_commands import (
    accept_override,
    create_override,
    diff_override,
    list_overrides,
    remove_override,
)
from devkit_dist.features.distribution.usecases.status import (
    ProjectListing,
    ProjectStatus,
    get_project_listing,
    get_project_status,
)
from devkit_dist.features.distribution.usecases.sync import sync_project
from devkit_dist.features.project import deprecated_table_notices
from devkit_dist.features.project.repositories.local_config import read_effective_config
from devkit_dist.features.project.repositories.receipt import OVERRIDES_PATH
from devkit_dist.features.project.services.presentation import language_notices, resolve_language

ConfigEdit = Callable[[list[InstalledBundle], dict[str, list[str]]], dict[str, Any]]


def _sync_and_save(
    root: Path,
    *,
    save: ConfigEdit | None,
    agents: list[str] | None = None,
    presets: dict[str, list[str]] | None = None,
    merge: bool = False,
    deselect: tuple[str, ...] = (),
    dry_run: bool = False,
    locked: bool = False,
    preview: bool = True,
    selector: tuple[str, str] = ("add", "SELECTIONS"),
) -> SyncResult:
    """Synchronize; ``save`` builds a configuration edit that the sync renders and writes under the project lock.

    ``merge`` joins ``presets`` with what each bundle already deploys, read
    from the configuration when the edit is rendered, instead of replacing it.
    Without ``save`` the selection applies to this run only; on ``dry_run`` the edit is
    rendered and listed (``.devkit/config.toml``) but never written. ``deselect`` applies to the run in either case, so a bundle the edit cannot
    name (one the receipt keeps deployed without an installed package) leaves
    the receipt. ``selector`` is the command and argument that named ``presets`` (``resolve_selection``).
    """
    with discover_bundles() as installed:
        requested = resolve_selection(installed, presets or {}, command=selector[0], target=selector[1])

        def selected() -> dict[str, list[str]]:
            return merge_selection(installed, read_config(root), requested) if merge else requested

        if save is not None:
            return sync_project(
                root,
                installed,
                deselect=deselect,
                dry_run=dry_run,
                preview=preview,
                save=lambda: prepare_config_update(root, **save(installed, selected())),
            )
        return sync_project(
            root,
            installed,
            agents=agents,
            presets=selected(),
            deselect=deselect,
            dry_run=dry_run,
            locked=locked,
            preview=preview,
        )


class SyncSelection(BaseUseCase):
    """Execute the sync selection application operation."""

    def execute(
        self,
        root: Path,
        *,
        agents: list[str] | None = None,
        presets: dict[str, list[str]] | None = None,
        save: bool = True,
        dry_run: bool = False,
        locked: bool = False,
        check: bool = False,
    ) -> SyncResult:
        """Replace requested selections and synchronize, persisting them unless ``save`` is false.

        ``check`` is ``sync --check``: a dry run without the post-sync preview.

        Unspecified selections retain their configured values. An empty agent list
        explicitly clears agents. Configuration and outputs commit together under
        the project lock; a dry run previews the same operation without writing.
        """
        if locked and (agents is not None or presets or dry_run or not save):
            raise ArgumentError("locked synchronization cannot change selections or preview; use an ordinary sync")
        persist = save and (bool(presets) or agents is not None)
        return _sync_and_save(
            root,
            save=(lambda _installed, selected: {"agents": agents, "presets": selected}) if persist else None,
            agents=agents,
            presets=presets,
            dry_run=dry_run,
            locked=locked,
            preview=not check,
            selector=("sync --preset", "--preset"),
        )


class AddSelection(BaseUseCase):
    """Execute the add selection application operation."""

    def execute(self, root: Path, presets: dict[str, list[str]], *, dry_run: bool = False) -> SyncResult:
        """Union requested presets with current selections and synchronize atomically."""
        return _sync_and_save(
            root,
            save=lambda _installed, selected: {"presets": selected},
            presets=presets,
            merge=True,
            dry_run=dry_run,
        )


class ListProject(BaseUseCase):
    """Execute the list project application operation."""

    def execute(self, root: Path) -> ProjectListing:
        """Discover installed content and read the project listing while resources are available."""
        with discover_bundles() as installed:
            return get_project_listing(root, installed)


class InspectProject(BaseUseCase):
    """Execute the inspect project application operation."""

    def execute(self, root: Path) -> ProjectStatus:
        """Discover installed content and inspect the project while resources are available."""
        with discover_bundles() as installed:
            return get_project_status(root, installed)


class CreateProjectOverride(BaseUseCase):
    """Execute the create project override application operation."""

    def execute(self, root: Path, selector: str, *, force: bool = False) -> OverrideChange:
        """Discover upstream content and create an override within its resource lifetime."""
        with discover_bundles() as installed:
            return create_override(root, installed, selector, force=force)


class DiffProjectOverride(BaseUseCase):
    """Execute the diff project override application operation."""

    def execute(self, root: Path, selector: str) -> OverrideDiff:
        """Discover upstream content and compare the override before releasing it."""
        with discover_bundles() as installed:
            return diff_override(root, installed, selector)


class AcceptProjectOverride(BaseUseCase):
    """Execute the accept project override application operation."""

    def execute(self, root: Path, selector: str) -> OverrideChange:
        """Discover upstream content and accept its baseline before releasing it."""
        with discover_bundles() as installed:
            return accept_override(root, installed, selector)


class RemoveProjectOverride(BaseUseCase):
    """Execute the remove project override application operation."""

    def execute(self, root: Path, selector: str) -> OverrideChange:
        """Discover upstream content and restore it while removing the override."""
        with discover_bundles() as installed:
            return remove_override(root, installed, selector)


class ListProjectOverrides(BaseUseCase):
    """Execute the list project overrides application operation."""

    def execute(self, root: Path) -> list[OverrideStatus]:
        """Discover upstream content and collect override drift before releasing it."""
        with discover_bundles() as installed:
            return list_overrides(root, installed)


class ValidateSource(BaseUseCase):
    """Execute the validate source application operation."""

    def execute(self, source: Path) -> dict[str, object]:
        loaded = load_bundle(source)
        return {"name": loaded.name, "version": loaded.version, "assets": len(loaded.assets)}


class PlanSource(BaseUseCase):
    """Execute the plan source application operation."""

    def execute(self, source: Path, preset: str | None, agents: tuple[str, ...]) -> BundlePlan:
        return plan_bundle(load_bundle(source), preset, list(agents) or None, source=str(source))


class ShowConfiguration(BaseUseCase):
    """Execute the show configuration application operation."""

    def execute(self, root: Path) -> ConfigurationReport:
        with project_lock(root, shared=True):
            read_config(root)
            result = read_effective_config(root)
            language = resolve_language(root)
            notices = [*language_notices(root), *deprecated_table_notices(root)]
        return ConfigurationReport(
            configuration=result.values,
            sources=result.sources,
            presentation_language=asdict(language),
            notices=notices,
        )


class RemoveSelection(BaseUseCase):
    """Execute the remove selection application operation."""

    def execute(self, root: Path, bundles: tuple[str, ...], *, dry_run: bool = False) -> SyncResult:
        # The presets each removed bundle deployed, for the command that selects it again (``OVERRIDE_RETAINED``).
        removed: dict[str, list[str]] = {}

        def save(installed: list[InstalledBundle], _selected: dict[str, list[str]]) -> dict[str, Any]:
            config = read_config(root)
            selected = effective_selection(installed, config, read_receipt(root))
            missing = sorted(set(bundles) - set(selected))
            if missing:
                raise SelectionError(
                    f"bundle is not selected: {', '.join(missing)}",
                    fix=devkit_command("status --bundles"),
                    target_files=["BUNDLES"],
                )
            removed.update({name: list(selected[name]) for name in bundles})
            # Deleting an entry would not deselect a bundle selected without one (auto-selected, or kept deployed
            # because its package no longer loads), so those are opted out. One kept deployed without an installed
            # package needs no entry: the run's deselection drops it from the receipt, and nothing selects it again.
            absent = set(selected) - set(config.presets) - {item.bundle.name for item in installed}
            absent -= unusable_bundles(installed).keys()
            automatic = {item.bundle.name for item in installed if item.auto_selected} | (
                set(selected) - set(config.presets) - absent
            )
            return {
                "deselect": [name for name in bundles if name not in automatic | absent],
                "opt_out": [name for name in bundles if name in automatic],
            }

        result = _sync_and_save(root, save=save, deselect=bundles, dry_run=dry_run)
        retained = [
            f"{OVERRIDES_PATH}/{name}/" for name in sorted(set(bundles)) if (root / OVERRIDES_PATH / name).is_dir()
        ]
        if retained:
            again = [
                f"{name}:{preset}"
                for name in sorted(set(bundles))
                if (root / OVERRIDES_PATH / name).is_dir()
                for preset in removed.get(name, [])
            ]
            result.notices.append(
                OverrideRetainedNotice(
                    f"overrides of removed bundles stay in place: {', '.join(retained)}",
                    f"To drop them instead, delete {', '.join(retained)}",
                    target_files=retained,
                    fix=devkit_command(f"add {' '.join(again)}") if again else None,
                )
            )
        return result


class PreviewConfigTemplate(BaseUseCase):
    """Execute the preview config template application operation."""

    def execute(self, root: Path) -> ConfigTemplateResult:
        """Preview the project configuration template without mutation."""
        return preview_config_template(root)


class RefreshConfigTemplate(BaseUseCase):
    """Execute the refresh config template application operation."""

    def execute(self, root: Path) -> ConfigTemplateResult:
        """Apply missing configuration template keys under the project lock."""
        return refresh_config_template(root)


class SyncGlobal(BaseUseCase):
    """Execute ``devkit sync --global``: the user-global installation, at the home directory."""

    def execute(
        self,
        *,
        agents: list[str] | None = None,
        presets: dict[str, list[str]] | None = None,
        save: bool = True,
        dry_run: bool = False,
    ) -> SyncResult:
        """Replace requested selections in the global ``config.toml`` (unless ``save`` is off) and synchronize."""
        root = home.user_home()
        persist = save and (bool(presets) or agents is not None)
        with global_advisories(), discover_bundles() as installed:
            requested = resolve_selection(installed, presets or {}, command="sync --preset", target="--preset")
            if persist:
                return sync_global(
                    root,
                    installed,
                    save=lambda: prepare_global_config_update(root, agents=agents, presets=requested),
                    dry_run=dry_run,
                )
            return sync_global(root, installed, agents=agents, presets=requested, dry_run=dry_run)


class AddGlobal(BaseUseCase):
    """Execute ``devkit add --global``."""

    def execute(self, presets: dict[str, list[str]], *, dry_run: bool = False) -> SyncResult:
        """Union requested presets with the global selection and synchronize atomically."""
        root = home.user_home()
        with global_advisories(), discover_bundles() as installed:
            requested = resolve_selection(installed, presets, command="add", target="SELECTIONS")

            def save() -> Any:
                current = read_global_config(root).config.presets
                merged = {
                    name: list(dict.fromkeys([*current.get(name, []), *values])) for name, values in requested.items()
                }
                return prepare_global_config_update(root, presets=merged)

            return sync_global(root, installed, save=save, dry_run=dry_run)


class RemoveGlobal(BaseUseCase):
    """Execute ``devkit remove --global``."""

    def execute(self, bundles: tuple[str, ...], *, dry_run: bool = False) -> SyncResult:
        """Delete the bundles' entries from the global ``config.toml`` and synchronize, pruning their files."""
        root = home.user_home()
        with global_advisories(), discover_bundles() as installed:

            def save() -> Any:
                configured = read_global_config(root).config
                receipt = read_receipt(root, check_disk=False, layout=GLOBAL_LAYOUT)
                selected = set(configured.presets) | set(receipt.selection.presets if receipt else ())
                missing = sorted(set(bundles) - selected)
                if missing:
                    raise SelectionError(
                        f"bundle is not selected globally: {', '.join(missing)}",
                        fix=global_command("status --bundles"),
                        target_files=["BUNDLES"],
                    )
                return prepare_global_config_update(root, deselect=bundles)

            return sync_global(root, installed, save=save, deselect=bundles, dry_run=dry_run)


class InspectGlobal(BaseUseCase):
    """Execute ``devkit status --global``."""

    def execute(self) -> GlobalStatus:
        with global_advisories(), discover_bundles() as installed:
            return global_status(home.user_home(), installed)


class ListGlobal(BaseUseCase):
    """Execute ``devkit status --global --bundles``."""

    def execute(self) -> ProjectListing:
        with global_advisories(), discover_bundles() as installed:
            return global_listing(home.user_home(), installed)


class RecoverGlobal(BaseUseCase):
    """Execute ``devkit sync --global --recover``."""

    def execute(self) -> int:
        return recover_global(home.user_home())
