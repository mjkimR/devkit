"""The opt-in file-level entrypoints of one capability rule (``ADR-rule-show`` decision 5).

A rule MAY carry an indented continuation line in its extent that starts with ``Entrypoints:`` followed by
comma-separated code spans, each a workspace-relative file path. Only a line whose label is visible prose
(``devkit_docs.features.documents.visible_lines``) counts, so a lookalike in a fenced or indented code block, an HTML
comment or a code span is never read; the items are then read from the line as written. Each path follows the entrypoint path
contract of ``CAP-TRACE-code-entrypoints`` (``devkit_docs.utils.paths.normalize``) and must name an existing file
(``devkit_docs.features.governance.services.entrypoint_paths.exists``); any other item is left out with
``RULE_ENTRYPOINT_INVALID``. Nothing here blocks: the warnings are surface only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from devkit_docs.base.errors import EntrypointsPathError
from devkit_docs.features.documents import Rule, visible_lines
from devkit_docs.features.evidence.models.errors import RuleEntrypointInvalidWarning
from devkit_docs.features.governance.services.entrypoint_paths import exists
from devkit_docs.utils.paths import normalize

LABEL = "Entrypoints:"
_SPAN = re.compile(r"`([^`]*)`")


@dataclass(frozen=True)
class RuleEntrypoints:
    """The existing files a rule's ``Entrypoints:`` lines name, normalized, in written order and once each, and a
    warning for every item left out."""

    paths: tuple[str, ...] = ()
    invalid: tuple[RuleEntrypointInvalidWarning, ...] = ()


def _items(text: str) -> list[str]:
    """The comma-separated items after the label, stripped; empty items are dropped."""
    return [item.strip() for item in text.split(",") if item.strip()]


def rule_entrypoints(root: Path, text: str, rule: Rule, rule_id: str, path: str) -> RuleEntrypoints:
    """The entrypoints of ``rule`` of the capability whose document text is ``text`` at the workspace-relative
    ``path``, checked against the workspace ``root``; ``rule_id`` names the rule in the warnings."""
    found: list[str] = []
    invalid: list[RuleEntrypointInvalidWarning] = []
    for visible in visible_lines(text):
        if not rule.line < visible.number <= rule.end_line:
            continue
        label = visible.text.lstrip()
        if label == visible.text or not label.startswith(LABEL):
            continue
        line = text[visible.offset : visible.offset + len(visible.text)]
        for item in _items(line.lstrip().removeprefix(LABEL)):
            reason, value = _check(root, item)
            if reason is not None:
                invalid.append(
                    RuleEntrypointInvalidWarning(
                        f"{rule_id}: entrypoint {item} {reason}; left out",
                        target_files=[f"{path}:{visible.number}"],
                    )
                )
            elif value not in found:
                found.append(value)
    return RuleEntrypoints(tuple(found), tuple(invalid))


def _check(root: Path, item: str) -> tuple[str | None, str]:
    """``(reason, path)``: why ``item`` is left out (``None`` when it is an existing file) and its normalized path."""
    span = _SPAN.fullmatch(item)
    if span is None:
        return "is not a code span holding a path", item
    try:
        value = normalize(span.group(1))
    except EntrypointsPathError:
        return "is not a literal workspace-relative path", item
    if exists(root, value, directory=True):
        return "names a directory; entrypoints of a rule are files", value
    if not exists(root, value):
        return "does not exist", value
    return None, value
