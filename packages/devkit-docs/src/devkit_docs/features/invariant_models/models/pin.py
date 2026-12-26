"""The checker a project pins in ``[tool.docs.models]``: exactly ``path``, ``version`` and ``sha256``.

``path`` is workspace-relative or starts with ``~/``, so several worktrees can share one file.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass

from devkit_core.core import is_safe_relpath

from devkit_docs.features.invariant_models.models.errors import ModelCheckerUndeclaredError

TABLE = "[tool.docs.models]"
HOME = "~/"
KEYS = ("path", "version", "sha256")
SHA256 = re.compile(r"[0-9a-f]{64}", re.ASCII)


@dataclass(frozen=True)
class CheckerPin:
    path: str
    version: str
    sha256: str


def checker_pin(raw: Mapping[str, object] | None) -> CheckerPin:
    """The pin in the table ``raw`` as the configuration holds it (``None`` without one);
    ``ModelCheckerUndeclaredError`` when it is missing or malformed."""
    if raw is None:
        raise ModelCheckerUndeclaredError(f"config {TABLE} is missing: no checker is pinned")
    if set(raw) != set(KEYS):
        raise ModelCheckerUndeclaredError(
            f"config {TABLE}: expected exactly the keys {', '.join(KEYS)}, got {', '.join(sorted(raw)) or 'none'}"
        )
    values: dict[str, str] = {}
    for key in KEYS:
        value = raw[key]
        if not isinstance(value, str) or not value.strip():
            raise ModelCheckerUndeclaredError(f"config {TABLE}: {key} must be a nonblank string, got {value!r}")
        values[key] = value
    if not is_safe_relpath(values["path"].removeprefix(HOME)):
        raise ModelCheckerUndeclaredError(
            f"config {TABLE}: path must be workspace-relative or start with {HOME}, without '..', got {values['path']!r}"
        )
    if SHA256.fullmatch(values["sha256"]) is None:
        raise ModelCheckerUndeclaredError(
            f"config {TABLE}: sha256 must be 64 lower-case hex digits, got {values['sha256']!r}"
        )
    return CheckerPin(**values)
