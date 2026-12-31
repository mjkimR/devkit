"""The installed docs starter files and the scope shared by the rule and the CLI."""

from __future__ import annotations

import tomllib
from collections.abc import Collection, Mapping
from pathlib import Path

from devkit_dist.features.project.models.strict_json import strict_json_loads


def seed_files() -> dict[str, bytes]:
    """Use package data from this installation, independent of the consumer checkout."""
    seed = Path(__file__).resolve().parents[3] / "bundles/docs/bundle/seed"
    return {
        path.relative_to(seed).as_posix(): path.read_bytes()
        for path in sorted((seed / "docs").rglob("*"))
        if path.is_file() and not path.is_symlink() and not path.name.startswith(".")
    }


def full_selection(config: bytes, receipt: bytes) -> bool:
    """An explicit project selection wins over an earlier or absent receipt."""
    try:
        presets = tomllib.loads(config.decode()).get("presets", {})
        if "docs" not in presets:
            presets = (
                strict_json_loads(receipt, reject_constants=True).get("selection", {}).get("presets", {})
                if receipt
                else {}
            )
        selected = presets.get("docs", [])
    except (AttributeError, TypeError, RecursionError, ValueError):
        # Configuration and receipt errors belong to their loaders. Never expand repair scope on error.
        return False
    names = [selected] if isinstance(selected, str) else selected
    return isinstance(names, list) and any(name in ("docs-skeleton", "all") for name in names)


def eligible_paths(seeds: Mapping[str, bytes], files: Collection[str], *, full: bool) -> set[str]:
    """Core needs a guide only for an area containing real documents, including nested ones."""
    candidates = {key for key in seeds if not key.startswith("docs/direction/steering/")}
    if full:
        return candidates
    areas = {key.removesuffix("README.md"): key for key in candidates if key.endswith("/README.md")}
    populated: set[str] = set()
    for path in files:
        if not path.startswith("docs/") or not path.endswith(".md") or path.endswith("/README.md"):
            continue
        if path.startswith(("docs/_archive/", "docs/packages/")) or any(p.startswith(".") for p in path.split("/")):
            continue
        for prefix, guide in areas.items():
            if path.startswith(prefix):
                populated.add(guide)
    return populated
