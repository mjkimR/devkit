"""Read the extension sources: a synced project's receipt and configuration, or one unsynced bundle source.

Receipt mode reads ``.devkit/installation.json`` (``devkit_dist.features.project``): each selected bundle's extension is
its ``document`` asset deployed at ``<bundle>/adaptive/extension.toml`` under ``.devkit/overrides/`` (a project
override) or ``.devkit/managed/``, and a bundle-source-relative path ``<rel>`` maps to the receipt's deployed file
``.devkit/overrides/<bundle>/<rel>`` when it exists, else ``.devkit/managed/<bundle>/<rel>``.
The project's ``[tool.devkit-adaptive]`` table of ``.devkit/config.toml`` follows. Bundle selection is the only
project fact read here; the development approach never is.

Bundle mode (``--bundle <dir>``) reads only ``<dir>/bundle.toml`` and ``<dir>/adaptive/extension.toml`` and prints a
path as ``<dir>`` joined with its bundle-relative path.
"""

from __future__ import annotations

import tomllib
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path, PurePath
from typing import Any

from devkit_core.base.errors import ArgumentError
from devkit_dist.features.project.models.receipt import MANAGED_PATH, OVERRIDES_PATH, Receipt
from devkit_dist.features.project.repositories.receipt import load_receipt

from devkit_adaptive.features.extensions.models.schema import (
    EXTENSION_PATH,
    KERNEL_BUNDLE,
    KERNEL_ROLES,
    PROJECT_CONFIG,
    PROJECT_SOURCE,
    PROJECT_TABLE,
    Source,
    kernel_role_file,
)


@dataclass(frozen=True)
class LoadedSource:
    """One source as read: ``data`` is its schema data (``None`` when ``error`` says why it could not be read);
    ``locate`` maps a path as the source writes it to the printed path, or ``None`` when nothing is deployed there;
    ``subagents`` are the subagent asset IDs the source's bundle ships."""

    source: Source
    data: dict[str, Any] | None
    locate: Callable[[str], str | None]
    subagents: frozenset[str] = frozenset()
    error: str | None = None


@dataclass(frozen=True)
class Workspace:
    """What resolution reads: the kernel role files, the sources in merge order, and ``base``, the directory every
    printed path is relative to (the project root, or the current directory in bundle mode)."""

    kernel_files: dict[str, str]
    sources: list[LoadedSource] = field(default_factory=list)
    base: Path = Path()

    def exists(self, printed: str) -> bool:
        return (self.base / printed).is_file()


def _read_toml(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8")), None
    except FileNotFoundError:
        return None, "file is missing; run devkit sync to restore the deployed copy"
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        return None, f"cannot be read as TOML: {exc}"


def _receipt_locator(receipt: Receipt, bundle: str, kind: str | None = None) -> Callable[[str], str | None]:
    """Map a bundle-relative path to the file the receipt deployed for it: the project override when one exists,
    else the managed copy (agent projections such as ``.claude/skills/`` never count)."""
    deployed = {path for asset in receipt.assets(kind) if asset.bundle == bundle for path in asset.paths}

    def locate(relative: str) -> str | None:
        candidates = (f"{OVERRIDES_PATH}/{bundle}/{relative}", f"{MANAGED_PATH}/{bundle}/{relative}")
        return next((path for path in candidates if path in deployed), None)

    return locate


def _project_source(root: Path) -> LoadedSource | None:
    data, error = _read_toml(root / PROJECT_CONFIG)
    source = Source(PROJECT_SOURCE, "project", PROJECT_CONFIG)
    if data is None:
        if error is not None and (root / PROJECT_CONFIG).exists():
            return LoadedSource(source, None, lambda relative: relative, error=error)
        return None
    tool = data.get("tool", {})
    table = tool.get(PROJECT_TABLE) if isinstance(tool, dict) else None
    if table is None:
        return None
    if not isinstance(table, dict):
        return LoadedSource(source, None, lambda relative: relative, error=f"[tool.{PROJECT_TABLE}] is not a table")
    return LoadedSource(source, table, lambda relative: relative)


def project_workspace(root: Path) -> Workspace:
    """The receipt-mode sources of the project at ``root``: selected bundles by name, then the project table.

    Without a receipt only the project table is read; a receipt that exists but is invalid raises ``ReceiptError``.
    """
    receipt = load_receipt(root)
    sources: list[LoadedSource] = []
    kernel_files = {role: f"{MANAGED_PATH}/{KERNEL_BUNDLE}/{kernel_role_file(role)}" for role, _ in KERNEL_ROLES}
    if receipt is not None:
        kernel = _receipt_locator(receipt, KERNEL_BUNDLE)
        kernel_files = {role: kernel(kernel_role_file(role)) or path for role, path in kernel_files.items()}
        for bundle in sorted(receipt.selection.presets):
            locate = _receipt_locator(receipt, bundle)
            extension = _receipt_locator(receipt, bundle, "document")(EXTENSION_PATH)
            if extension is None:
                continue
            subagents = frozenset(asset.id for asset in receipt.assets("subagent") if asset.bundle == bundle)
            data, error = _read_toml(root / extension)
            sources.append(LoadedSource(Source(bundle, "bundle", extension), data, locate, subagents, error))
    project = _project_source(root)
    if project is not None:
        sources.append(project)
    return Workspace(kernel_files, sources, root)


def bundle_workspace(directory: Path) -> Workspace:
    """The one source of the unsynced bundle at ``directory`` (as given, so printed paths keep its spelling).

    Raises ``ArgumentError`` when ``directory`` is not a directory or its ``bundle.toml`` or
    ``adaptive/extension.toml`` is missing or ``bundle.toml`` is unreadable.
    """
    fix = "Pass --bundle the bundle source directory that holds bundle.toml and adaptive/extension.toml"
    if not directory.is_dir():
        raise ArgumentError(f"--bundle {directory}: not a directory", target_files=["--bundle"], fix=fix)
    manifest, error = _read_toml(directory / "bundle.toml")
    if manifest is None:
        reason = "has no bundle.toml" if error and error.startswith("file is missing") else f"bundle.toml {error}"
        raise ArgumentError(f"--bundle {directory}: {reason}", target_files=["--bundle"], fix=fix)
    name = manifest.get("name")
    assets = manifest.get("assets", [])
    if not isinstance(name, str) or not name or not isinstance(assets, list):
        raise ArgumentError(
            f"--bundle {directory}: bundle.toml needs a name and an [[assets]] array",
            target_files=["--bundle"],
            fix=fix,
        )
    if not (directory / EXTENSION_PATH).is_file():
        raise ArgumentError(f"--bundle {directory}: has no {EXTENSION_PATH}", target_files=["--bundle"], fix=fix)
    subagents = frozenset(
        str(asset.get("id")) for asset in assets if isinstance(asset, dict) and asset.get("kind") == "subagent"
    )

    def printed(relative: str) -> str:
        return PurePath(directory, relative).as_posix()

    def locate(relative: str) -> str | None:
        return printed(relative) if (directory / relative).exists() else None

    data, error = _read_toml(directory / EXTENSION_PATH)
    source = LoadedSource(Source(name, "bundle", printed(EXTENSION_PATH)), data, locate, subagents, error)
    kernel_files = {role: f"{MANAGED_PATH}/{KERNEL_BUNDLE}/{kernel_role_file(role)}" for role, _ in KERNEL_ROLES}
    return Workspace(kernel_files, [source], Path())
