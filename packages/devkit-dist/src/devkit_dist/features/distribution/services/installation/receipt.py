"""The installation receipt as its writer sees it: strict reading plus devkit's ownership policy, and serialization.

``devkit_dist.features.project.repositories.receipt`` owns the schema and the typed model every package
reads. This module adds what only the writer knows (which destinations the
receipt may own, which agents and asset paths are valid) and turns the model
back into the JSON devkit writes.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from devkit_dist.base.errors import ConfigError, ReceiptError
from devkit_dist.features.distribution.models.content import Content, json_content
from devkit_dist.features.distribution.models.errors import BundleError
from devkit_dist.features.distribution.models.layout import Layout
from devkit_dist.features.distribution.models.results import (
    asset_json,
    overrides_json,
    package_json,
    seeded_json,
    selection_json,
    tool_json,
)
from devkit_dist.features.distribution.models.settings import AGENT_NAMES, NATIVE_ROOTS, global_command
from devkit_dist.features.distribution.services.bundles.manifest import seed_target
from devkit_dist.features.distribution.services.installation.config import parse_presets
from devkit_dist.features.distribution.services.installation.workspace import (
    METADATA,
    WORKSPACE_LAYOUT,
    checked_path,
    owned_path,
    snapshot,
)
from devkit_dist.features.host import HookDefinition, HostError, adapter_for
from devkit_dist.features.project.repositories.receipt import (
    MANAGED_PATH,
    OVERRIDES_PATH,
    RECEIPT_PATH,
    Receipt,
    parse_receipt,
)


def asset_path_allowed(bundle: str, name: str, layout: Layout = WORKSPACE_LAYOUT) -> bool:
    """Whether an asset's recorded path is one devkit writes for ``bundle``: owned, or that bundle's override.

    At another ``layout`` than the workspace's (the user-global installation) there are no overrides, and the owned
    destinations are the layout's own.
    """
    if layout != WORKSPACE_LAYOUT:
        return name not in layout.metadata and name.startswith(layout.owned_prefixes)
    return name.startswith(f"{OVERRIDES_PATH}/{bundle}/") or (
        name not in METADATA and name.startswith((f"{MANAGED_PATH}/", *(f"{native}/" for native in NATIVE_ROOTS)))
    )


def read_receipt(root: Path, *, check_disk: bool = True, layout: Layout = WORKSPACE_LAYOUT) -> Receipt | None:
    """The validated receipt of ``root``; ``None`` when there is none.

    A malformed receipt, or one that claims paths devkit never writes, is
    ``ReceiptError`` (``RECEIPT_INVALID``); a symlink or non-regular file at a
    recorded path is ``UnsafeWorkspaceError``, unless ``check_disk`` is off for
    a reader that checks each path itself (``devkit status`` reports them).
    Outside a workspace the error names the layout's receipt, which no version control restores.
    """
    if layout is WORKSPACE_LAYOUT:
        return _read_receipt(root, check_disk, layout)
    try:
        return _read_receipt(root, check_disk, layout)
    except ReceiptError as exc:
        shown = f"~/{layout.receipt}"
        raise ReceiptError(
            exc.message.replace(RECEIPT_PATH, layout.receipt).replace(layout.receipt, shown),
            target_files=[shown],
            fix=f"Move {shown} aside, then run `{global_command('sync')}`",
            what_to_report=f"Whether to move {shown} aside: the files it recorded are then unowned, and the sync stops"
            " on each one until it is deleted",
        ) from exc


def _read_receipt(root: Path, check_disk: bool, layout: Layout) -> Receipt | None:
    path = layout.receipt
    content = snapshot(root, path)
    if content is None:
        return None
    receipt = parse_receipt(content.data)
    for name in receipt.file_records:
        if name in layout.metadata or name.startswith(f"{OVERRIDES_PATH}/"):
            raise ReceiptError(f"{path}: receipt cannot own installation metadata: {name}")
        if not name.startswith(layout.owned_prefixes):
            raise ReceiptError(f"{path}: files: path outside what devkit owns: {name}")
        if check_disk:
            owned_path(root, name, layout)
    if not set(receipt.selection.agents) <= set(AGENT_NAMES):
        raise ReceiptError(f"{path}: selection.agents: unsupported agent")
    try:
        parse_presets({name: list(values) for name, values in receipt.selection.presets.items()}, "receipt")
        for entry in receipt.seeded:
            seed_target(entry.path, "receipt seeded")
    except (ConfigError, BundleError) as exc:
        raise ReceiptError(f"{path}: {exc.message}") from exc
    for asset in receipt.asset_records:
        for name in (*asset.paths, *asset.entrypoints):
            if not asset_path_allowed(asset.bundle, name, layout):
                raise ReceiptError(f"{path}: invalid asset path: {name}")
            if check_disk:
                checked_path(root, name)
    for record in receipt.host_hooks:
        try:
            adapter = adapter_for(record.host)
            adapter.validate(
                HookDefinition(record.host, record.event, record.handler, record.matcher, record.timeout), RECEIPT_PATH
            )
            if record.command != adapter.command(record.asset):
                raise ReceiptError(f"{RECEIPT_PATH}: invalid host hook command")
            if record.host not in receipt.selection.agents or not any(
                asset.kind == "hook" and f"{asset.bundle}:{asset.id}" == record.asset for asset in receipt.asset_records
            ):
                raise ReceiptError(f"{RECEIPT_PATH}: host hook must belong to a selected host and hook asset")
        except HostError as exc:
            raise ReceiptError(f"{RECEIPT_PATH}: invalid host hook registration: {exc.message}") from exc
    return receipt


def receipt_json(receipt: Receipt) -> dict[str, Any]:
    """The JSON object devkit writes for ``receipt`` (optional keys only when they carry data)."""
    value: dict[str, Any] = {
        "schema": receipt.schema,
        "packages": [package_json(item) for item in receipt.packages],
        "selection": selection_json(receipt.selection),
        "assets": [asset_json(asset) for asset in receipt.asset_records],
        "files": {
            name: {"sha256": record.sha256, "mode": record.mode} for name, record in receipt.file_records.items()
        },
    }
    if receipt.tool is not None:
        value["tool"] = tool_json(receipt.tool)
    if receipt.overrides:
        value["overrides"] = overrides_json(receipt.overrides)
    if receipt.seeded:
        value["seeded"] = seeded_json(receipt.seeded)
    if receipt.guidance_block is not None:
        value["guidance_block"] = receipt.guidance_block
    if receipt.host_hooks:
        value["host_hooks"] = [asdict(record) for record in receipt.host_hooks]
    return value


def receipt_content(receipt: Receipt) -> Content:
    return json_content(receipt_json(receipt))
