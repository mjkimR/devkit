"""Model family aliases and reasoning efforts, checked against the entries of the Codex models cache.

The entries are those ``repositories.models_cache.read_models`` returns. A family alias (``astra``, ``luna``, ``terra``, ``sol``; any case; optional
``-latest``) resolves to the newest listed model of that family: the highest numeric version of
``gpt-<version>-<family>``, then the lowest priority, then the lexically first slug.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from devkit.advisory import ArgumentError

from devkit_dispatch.features.codex.models.errors import CodexModelInvalidError

FAMILIES = frozenset({"astra", "luna", "terra", "sol"})


def family_of(model: str) -> str | None:
    """The family ``model`` names as an alias, or ``None`` for a concrete slug."""
    family = model.lower().removesuffix("-latest")
    return family if family in FAMILIES else None


def _supported_efforts(entry: dict[str, Any]) -> list[str]:
    levels = entry.get("supported_reasoning_levels")
    if not isinstance(levels, list):
        return []
    efforts: list[str] = []
    for item in levels:
        if isinstance(item, dict) and isinstance(item.get("effort"), str):
            efforts.append(item["effort"])
        elif isinstance(item, str):
            efforts.append(item)
    return efforts


def _priority(entry: dict[str, Any]) -> float:
    priority = entry.get("priority")
    if isinstance(priority, bool) or not isinstance(priority, (int, float)) or math.isnan(priority):
        return math.inf
    return float(priority)


def _latest(entries: list[dict[str, Any]], family: str, alias: str, cache_path: Path) -> dict[str, Any]:
    listed = [entry for entry in entries if entry.get("visibility") == "list"]
    pattern = re.compile(rf"gpt-(\d+(?:\.\d+)*)-{family}")
    candidates: list[tuple[tuple[int, ...], float, str, dict[str, Any]]] = []
    for entry in listed:
        match = pattern.fullmatch(entry["slug"])
        if match:
            version = tuple(int(part) for part in match[1].split("."))
            candidates.append((version, _priority(entry), entry["slug"], entry))
    if not candidates:
        available = ", ".join(sorted({entry["slug"] for entry in listed})) or "(none)"
        raise CodexModelInvalidError(
            f"no listed Codex model in {cache_path} matches the family alias {alias!r}",
            f"Listed models: {available}",
            target_files=[str(cache_path)],
            fix="Pass one of the listed model slugs with --model",
        )
    newest = max(version for version, *_ in candidates)
    return min((c for c in candidates if c[0] == newest), key=lambda c: (c[1], c[2]))[3]


def resolve_model(model: str, effort: str, entries: list[dict[str, Any]] | None, cache_path: Path) -> str:
    """The model slug to pass to Codex for ``model``, its ``effort`` checked against the cache's levels.

    ``entries`` are the cache's model entries, ``None`` when ``cache_path`` is not a file; ``cache_path`` is only
    named in advisories. Without a cache file a concrete slug is passed as given and an alias is ``CODEX_MODEL_INVALID``; a cache
    that cannot be parsed or holds no models list is ``CODEX_MODEL_INVALID``; a slug the cache does not list is
    ``CODEX_MODEL_INVALID`` unless the list is empty. An effort the selected model does not list, when it lists any,
    is ``ARGUMENT_INVALID``.
    """
    family = family_of(model)
    if entries is None:
        if family is not None:
            raise CodexModelInvalidError(
                f"the Codex model alias {model!r} needs the Codex models cache, and {cache_path} does not exist",
                target_files=[str(cache_path)],
                fix="Pass a concrete model slug with --model, or run the Codex CLI once so that it writes its cache",
            )
        return model
    by_slug = {entry["slug"]: entry for entry in entries}
    if family is not None:
        selected = _latest(entries, family, model, cache_path)
    elif model in by_slug:
        selected = by_slug[model]
    elif not by_slug:
        return model
    else:
        raise CodexModelInvalidError(
            f"the Codex model {model!r} is not in the models cache {cache_path}",
            f"Available models: {', '.join(sorted(by_slug))}",
            target_files=[str(cache_path)],
            fix="Pass one of the available model slugs with --model",
        )
    slug = selected["slug"]
    supported = _supported_efforts(selected)
    if supported and effort not in supported:
        raise ArgumentError(
            f"--effort {effort!r} is not a reasoning effort of {slug}",
            f"Supported efforts for {slug}: {', '.join(supported)}",
            target_files=["--effort"],
            fix=f"Pass one of the supported efforts: {', '.join(supported)}",
        )
    return slug
