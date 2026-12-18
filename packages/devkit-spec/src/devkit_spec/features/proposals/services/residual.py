"""Report reference definitions and fenced examples left outside automatic link relocation."""

from __future__ import annotations

import os
import re
from collections.abc import Iterable, Iterator
from pathlib import Path

from devkit_agt.features.rules import LineKind, extract_links, scan
from devkit_agt.features.rules.models.markdown import local_target

from devkit_spec.features.proposals.services.history import _origin
from devkit_spec.features.proposals.services.rewrite import (
    LINK,
    UNREADABLE,
    RelocationPlan,
    RewriteReport,
    Unresolved,
    _display,
    _read,
    _relocated,
)

REVIEW = "review"
_CONTAINERS = re.compile(r"^[ \t]*(?:(?:>|(?:[-+*]|[0-9]{1,9}[.)])(?=[ \t]))[ \t]*)*")
_LABEL_CHAR = r"(?:\\.|[^\[\]\\])"
_LABEL = re.compile(rf"^\[{_LABEL_CHAR}+\]:[ \t]*")
_PARTIAL_LABEL = re.compile(rf"\[{_LABEL_CHAR}*")


def _targets(text: str) -> Iterator[tuple[int, str]]:
    """Yield the destination line and spelling, including a definition continued after its colon."""
    if "]:" not in text and "](" not in text:
        return
    pending = False
    label_start = ""
    for line in scan(text, frontmatter=True):
        if line.kind not in (LineKind.PROSE, LineKind.CODE):
            pending = False
            label_start = ""
            continue
        content = line.text
        if line.kind == LineKind.CODE:
            content = line.line.removesuffix("\r")
            for link in extract_links(content):
                yield line.number, link.target
        content = _CONTAINERS.sub("", content)
        # Join only consecutive label lines, bounded by Markdown's 999-character label limit.
        if label_start and content and not content.startswith("["):
            content = label_start + "\n" + content
        label_start = ""
        if len(content) <= 1000 and _PARTIAL_LABEL.fullmatch(content):
            label_start = content
            pending = False
            continue
        label = _LABEL.match(content)
        if label:
            content = content[label.end() :]
            pending = not content
            if pending:
                continue
        elif not pending:
            continue
        pending = False
        # Definitions share the inline destination and optional title grammar.
        links = extract_links(f"[ref]({content})")
        if links and links[0].start == 0:
            yield line.number, links[0].target


def report_residual_links(root: Path, files: Iterable[str], plan: RelocationPlan, report: RewriteReport) -> None:
    """Review only targets that pointed into the proposal and no longer reach their relocated destination."""
    for file in files:
        display = _display(root, file)
        try:
            text = _read(file)
        except (OSError, UnicodeDecodeError):
            unreadable = Unresolved(display, 0, LINK, "", UNREADABLE)
            if unreadable not in report.unresolved:
                report.unresolved.append(unreadable)
            continue
        base = os.path.dirname(_origin(file, plan))
        here = os.path.dirname(file)
        for number, target in _targets(text):
            local = local_target(target)
            if local is None or "\0" in local.path:
                continue
            original = os.path.normpath(os.path.join(base, local.path))
            if not plan.contains(original):
                continue
            expected = plan.dir_target if original == plan.proposal and plan.dir_target else _relocated(plan, original)
            if os.path.normpath(os.path.join(here, local.path)) != expected:
                report.unresolved.append(Unresolved(display, number, LINK, target, REVIEW))
