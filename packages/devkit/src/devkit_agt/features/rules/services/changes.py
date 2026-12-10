"""Pure change-range calculations."""

from __future__ import annotations

import difflib
import hashlib
import unicodedata
from collections.abc import Iterable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from devkit_agt.features.rules.models.contracts import RuleContext

from devkit_agt.features.rules.models.changes import ChangeHunk, FileChange, LineRange


def file_change(path: str, before: bytes, after: bytes, *, mode: str, base: str, status: str) -> FileChange:
    if b"\0" in before or b"\0" in after:
        raise ValueError("binary content has no textual change evidence")
    old, new = before.decode("utf-8"), after.decode("utf-8")
    hunks = tuple(
        ChangeHunk(LineRange(i + 1, j + 1), LineRange(k + 1, end + 1))
        for tag, i, j, k, end in difflib.SequenceMatcher(
            None, old.splitlines(keepends=True), new.splitlines(keepends=True), autojunk=False
        ).get_opcodes()
        if tag != "equal"
    )

    def digest(value: bytes) -> str:
        return hashlib.sha256(value).hexdigest()

    return FileChange(path, status, mode, base, digest(before), digest(after), old, new, hunks)


def refresh_context_changes(ctx: RuleContext, *, modified: Iterable[str] = (), all_changes: bool = False) -> None:
    """Capture a new immutable pass against the original before-side identity."""
    from types import MappingProxyType

    from devkit_agt.features.rules.repositories.workspace.changes import capture_changes

    outputs = tuple(relative for path in modified if (relative := ctx.relative_path(path)) is not None)
    captured = capture_changes(
        ctx.workspace_root,
        ctx.cache,
        snapshot=ctx.snapshot,
        base=ctx.change_base or None,
        explicit=tuple(dict.fromkeys((*ctx.changed_files, *outputs))),
    )
    evidence: dict[str, FileChange] = {}
    for raw in captured.files:
        selected = tuple(unicodedata.normalize("NFC", t) for t in (*ctx.change_targets, *outputs))
        logical = unicodedata.normalize("NFC", raw.path)
        if (
            ctx.has_targets
            and not all_changes
            and not (ctx.snapshot is not None and raw.path in ctx.snapshot.deleted)
            and not any(t == "." or logical == t or logical.startswith(t.rstrip("/") + "/") for t in selected)
        ):
            continue
        if ctx._excluded(raw.path):
            continue
        try:
            if not raw.available:
                raise ValueError("unavailable source bytes")
            evidence[raw.path] = file_change(
                raw.path, raw.before, raw.after, mode=captured.mode, base=captured.base, status=raw.status
            )
        except (ValueError, UnicodeError):
            evidence[raw.path] = FileChange(
                raw.path, "unavailable", captured.mode, captured.base, "", "", "", "", (), False
            )
    ctx.changes = MappingProxyType(evidence)
    ctx.change_base = captured.base
    ctx.change_available = captured.available
