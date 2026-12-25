"""Reads ``[tool.shared]`` of ``.devkit/config.toml``."""

from __future__ import annotations

import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from devkit_core.core.paths import is_safe_relpath
from devkit_dist.features.project.repositories.project import config_table, read_project_config

from devkit_agt.features.shared.models.config import SharedConfig, SharedPath
from devkit_agt.features.shared.models.errors import SharedConfigError

TOPIC = re.compile(r"[a-z0-9][a-z0-9-]*\Z")


def _directory(value: object, where: str) -> str:
    if not isinstance(value, str) or not is_safe_relpath(value, canonical=True):
        raise SharedConfigError(f"{where} must be a relative /-separated path inside the workspace")
    return value


def shared_config(data: Mapping[str, Any]) -> SharedConfig | None:
    """The ``[tool.shared]`` table of a parsed ``.devkit/config.toml``, checked; ``None`` when it is absent."""
    tool = config_table(data.get("tool", {}), "tool", SharedConfigError)
    if "shared" not in tool:
        return None
    table = config_table(tool["shared"], "tool.shared", SharedConfigError)
    if unknown := sorted(set(table) - {"topics", "paths"}):
        raise SharedConfigError(f"[tool.shared]: unknown keys: {unknown}")
    topics = table.get("topics")
    if not isinstance(topics, list) or not topics:
        raise SharedConfigError("[tool.shared]: topics must be a non-empty array of names")
    for topic in topics:
        if not isinstance(topic, str) or not TOPIC.match(topic):
            raise SharedConfigError(f"[tool.shared]: topic {topic!r} must be lowercase letters, digits and hyphens")
    if len(set(topics)) != len(topics):
        raise SharedConfigError("[tool.shared]: topics repeats a name")
    entries = table.get("paths")
    if not isinstance(entries, list) or not entries:
        raise SharedConfigError("[tool.shared]: at least one [[tool.shared.paths]] table is needed")
    paths = []
    for number, entry in enumerate(entries, 1):
        where = f"tool.shared.paths entry {number}"
        fields = config_table(entry, where, SharedConfigError)
        if unknown := sorted(set(fields) - {"path", "for"}):
            raise SharedConfigError(f"{where}: unknown keys: {unknown}")
        target = _directory(fields["for"], f"{where}: for") if "for" in fields else None
        paths.append(SharedPath(_directory(fields.get("path"), f"{where}: path"), target))
    return SharedConfig(tuple(topics), tuple(paths))


def missing_paths(root: Path, config: SharedConfig) -> list[str]:
    """The configured paths that do not exist; each would silently hide its symbols."""
    return sorted({entry.path for entry in config.paths if not (root / entry.path).exists()})


def load_shared_config(root: Path) -> SharedConfig | None:
    """The checked ``[tool.shared]`` of the project at ``root``; ``None`` when it is absent.

    A configured path that does not exist is ``SHARED_CONFIG_INVALID``.
    """
    config = shared_config(read_project_config(root))
    if config is not None and (missing := missing_paths(root, config)):
        raise SharedConfigError(f"[tool.shared]: paths that do not exist: {missing}")
    return config
