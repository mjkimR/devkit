"""``RULE-code-entrypoints``: every ``entrypoints`` path of a capability or use case exists in the workspace.

Checks the entrypoint-bearing documents (``entrypoint_paths.entrypoint_bearing``: capabilities, use cases and design
bundle anchors under ``docs/`` or ``docs/packages/<name>/``, or under the archive ``_archive/`` of either, judged on
the logical path) that declare ``entrypoints``:

- the field is a list, and each item a string;
- each item is a literal workspace-relative path (``devkit_docs.utils.paths.normalize``: no glob, absolute path,
  ``..`` segment, backslash, colon or control character);
- each path is a file or directory inside the workspace, symbolic links resolved (one pointing outside counts as
  missing). A snapshot run (``check --staged``, ``--ci``) checks against the snapshot's tree, where an empty
  directory does not exist.

An omitted field and an empty list pass. A ``status: planned`` document's paths need not exist and are not reported
for a snapshot deletion (``ADR-living-spec-lifecycle-status``); a retired document keeps every check. Not fixable: the rule never guesses whether the code moved or the
declaration is obsolete. Reported for the targeted documents (devkit's targeting) and, in a snapshot run, also for
every current document that declares a path the diff deletes: a commit that removes code without touching the
document declaring it is caught by the commit gate and CI, not only by a whole-workspace run.
"""

from __future__ import annotations

import yaml
from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import locate

from devkit_docs.base.errors import EntrypointsPathError
from devkit_docs.features.documents import PLANNED, Document, DocumentIndex, definition, field_node, living_status
from devkit_docs.features.governance import document_index, reportable
from devkit_docs.features.governance.services.entrypoint_paths import entrypoint_bearing, exists
from devkit_docs.utils.paths import covers, normalize

RULE_ID = "RULE-code-entrypoints"
FIELD = "entrypoints"
REMEDIATION = (
    "Update entrypoints to existing workspace-relative files or directories, or restore the missing paths; "
    "remove obsolete declarations"
)


class CodeEntrypointsRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="code-entrypoints",
            description="Every entrypoints path of a capability or use case is an existing workspace file or directory.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        index = document_index(ctx)
        found: list[Violation] = []
        for document in index.documents:
            if FIELD not in document.frontmatter or not definition(document.kind).entrypoints:
                continue
            if not entrypoint_bearing(document.path):
                continue
            if not (reportable(ctx, index, document) or _declares_deleted(ctx, index, document)):
                continue
            found.extend(self._check(ctx, document))
        return found

    def _check(self, ctx: RuleContext, document: Document) -> list[Violation]:
        value = document.frontmatter[FIELD]
        key_line, item_lines = _lines(ctx.cache.read_text(document.path))
        if not isinstance(value, list):
            return [self._violation(document, key_line, f"{FIELD} must be an array of path strings")]
        found = []
        for position, item in enumerate(value):
            line = item_lines[position] if position < len(item_lines) else key_line
            if not isinstance(item, str):
                found.append(self._violation(document, line, f"{FIELD} must contain only path strings"))
                continue
            try:
                path = normalize(item)
            except EntrypointsPathError as exc:
                found.append(self._violation(document, line, exc.message))
                continue
            if not _planned(document) and not exists(ctx.workspace_root, path):
                found.append(
                    self._violation(document, line, f"Dead code entrypoint: {item!r} (missing or outside workspace)")
                )
        return found

    def _violation(self, document: Document, line: int, message: str) -> Violation:
        return Violation(rule_id=self.id, file=document.path, line=line, message=message, remediation=REMEDIATION)


def _planned(document: Document) -> bool:
    """Whether ``document`` describes code not built yet (``status: planned``, ``CAP-TRACE-code-entrypoints`` 3.2 rule
    5): its paths need not exist, while the list, string and path-contract checks still apply."""
    return living_status(document.frontmatter.get("status")) == PLANNED


def _declares_deleted(ctx: RuleContext, index: DocumentIndex, document: Document) -> bool:
    """In a snapshot run, whether a current, non-excluded document declares a path the diff deletes.

    The commit gate targets only the files a commit changes; a commit that deletes code without touching the document
    declaring it would otherwise pass, so such a document is checked too.
    """
    snapshot = ctx.snapshot
    if snapshot is None or not snapshot.deleted or index.is_historical(document) or _planned(document):
        return False
    if any(match_path(pattern, document.path) for pattern in ctx.exclude):
        return False
    value = document.frontmatter.get(FIELD)
    if not isinstance(value, list):
        return False
    declared: list[str] = []
    for item in value:
        if not isinstance(item, str):
            continue
        try:
            declared.append(normalize(item))
        except EntrypointsPathError:
            continue
    return any(covers(entry, deleted) for entry in declared for deleted in snapshot.deleted)


def _lines(text: str) -> tuple[int, list[int]]:
    """The 1-based line of the ``entrypoints`` key and of each of its list items (``1`` and none when unknown)."""
    try:
        block = locate(text)
    except FrontmatterError:
        return 1, []
    if block is None:
        return 1, []
    first = text.count("\n", 0, block.header_start) + 1
    try:
        found = field_node(block.header, FIELD, source="capability frontmatter")
    except yaml.YAMLError:
        return 1, []
    if found is None:
        return 1, []
    key, value = found
    items = value.value if isinstance(value, yaml.SequenceNode) else []
    return first + key.start_mark.line, [first + item.start_mark.line for item in items]
