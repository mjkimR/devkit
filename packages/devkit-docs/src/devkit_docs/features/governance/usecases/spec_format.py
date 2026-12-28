"""``RULE-spec-format``: Living Spec documents, proposals and milestones carry a frontmatter block with ``id``,
``title`` and ``status``.

Knowledge files under ``reference/knowledge/`` use their own header, entry and evidence grammar without a status
or automatic fixes. A registered package named ``materials`` follows that grammar too.

Checks every document file (``documents.is_document_path``) under the directory of each kind whose ``format_scope``
is not ``none`` (``docs/behavior/capabilities/``, ``docs/behavior/usecases/``, ``docs/behavior/ux/``, ``docs/system/architecture/``, ``docs/system/designs/``,
``docs/system/domain/``, ``docs/reference/operations/``, ``docs/direction/invariants/``, ``docs/work/proposals/`` and ``docs/work/roadmap/``), and under the same Living Spec and
roadmap directories of every namespace docs root (``docs/packages/<name>/``, registered in
``[[tool.docs.namespaces]]``), and under the archive of each of these docs roots (``<root>/_archive/<directory>/``
for each such directory that is archivable, ``CAP-DOCS-document-model#logical-path``) with the checks and exclusions
of its logical directory, outside ``materials/`` directories, whether or not it declares a well-formed ID:

- a file without a frontmatter block (fixable);
- a frontmatter block that does not follow devkit's grammar (unclosed, invalid YAML, not a mapping);
- a missing or blank ``id``, ``title`` or ``status`` (fixable), or one that is not a string;
- a Living Spec ``status`` other than ``planned``, ``active`` or ``retired`` in lower case
  (``ADR-living-spec-lifecycle-status``): ``deprecated`` and case or space variants of the three are fixable (rewritten
  to ``retired`` and the lower-case value, only on the ``status:`` line); ``draft`` and ``proposed`` are reported with a
  remediation naming ``planned`` for unbuilt and ``active`` for built behavior; every other value names the three.
  Architecture documents get these checks but not the formal role checks below.

The fix prepends a block to a file without one (``id`` the ID the path derives, ``title`` the first ``# `` heading
without a leading ``[ID]``, else the file stem, the kind's default ``status`` (``planned`` for Living Spec kinds and milestones, ``open`` for
proposal feedback, ``draft`` otherwise) and ``created_at`` today) and fills the missing
fields of an existing block with the same values, adding ``created_at`` when neither ``created_at``, ``created`` nor
``date`` is set. The path derives the ID (``_derived_id``) of a capability or use case (the file stem), of a design
bundle anchor ``<area>/DESIGN-<slug>/design.md`` (the bundle directory name, also the default title), of a single-file
proposal ``PROP-<slug>.md`` or a PADR ``PROP-<slug>/decisions/PADR-<name>.md`` (the stem), of a bundle's
``proposal.md`` (``PROP-<slug>``) and of its ``target-docs.md`` (``PROP-<slug>-target``); any other file under
``docs/work/proposals/`` derives none, so its missing ``id`` is reported but not fixed (the fix still fills the other
fields). It never touches a file the check accepts, a malformed block or a field of the wrong type. Done/dropped milestone documents are history and checked only when explicitly targeted.
Formal role support (``role_artifacts.support_of``: every file of a design bundle but its anchor, every file under a
domain or operations ``<ID>/artifacts/``) is out of scope, valid or not: ``RULE-id-convention`` checks it, and the
fix never gives it an ID.

The ``namespace`` field of a bundle anchor (``docs/work/proposals/PROP-<slug>/proposal.md``, a single-file proposal
``docs/work/proposals/PROP-<slug>.md`` or ``specs/<month>/<bundle>/spec.md``), when present, must be a string naming ``global`` or a registered namespace; it is not fixable. Anchors are
reported as the other rules report documents (a completed spec only when explicitly targeted), except that a run
targeting ``.devkit/config.toml`` checks every current anchor, because a change to the registry can invalidate them.
On a proposal anchor (``docs/work/proposals/PROP-<slug>/proposal.md`` or ``docs/work/proposals/PROP-<slug>.md``), the optional
``planning_effort`` and ``dev_effort`` hint fields, when present, must each be a string in ``low | medium | high``
(not fixable).
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

import yaml
from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import BOM, load_header, locate, scalar
from devkit_dist.base.docs_layout import previous_path
from devkit_dist.features.project.repositories.receipt import CONFIG_PATH

from devkit_docs.base.layout import (
    DEV_EFFORT,
    EFFORTS,
    PLANNING_EFFORT,
    PROPOSAL_FILE,
    PROPOSALS,
    TARGET_DOCS,
    is_proposal_anchor,
    is_spec_anchor,
    unnamespaced,
)
from devkit_docs.features.documents import (
    ARCHIVE,
    LIVING_SPEC_STATUSES,
    MILESTONE_STATUSES,
    RETIRED,
    Document,
    DocumentIndex,
    FormatScope,
    KindDefinition,
    archivable_directories,
    by_prefix,
    definitions,
    field_node,
    is_document_path,
    living_status,
)
from devkit_docs.features.documents.models.namespace import GLOBAL, Namespace
from devkit_docs.features.documents.services.namespaces import living_path
from devkit_docs.features.documents.services.workspace import classify_workspace
from devkit_docs.features.governance import (
    FIX_COMMAND,
    document_index,
    explicitly_targeted,
    field_line,
    namespaces,
    reportable,
    workspace_problems,
)
from devkit_docs.features.governance.services.documents import FormatProblem as _Problem
from devkit_docs.features.governance.services.documents import (
    is_knowledge_path,
    is_material_path,
    misplaced_knowledge,
    require_layout,
)
from devkit_docs.features.governance.services.knowledge import knowledge_problems
from devkit_docs.features.governance.services.role_artifacts import ROLE_KINDS, role_row, support_of

RULE_ID = "RULE-spec-format"
NAMESPACE_FIELD = "namespace"
EFFORT_FIELDS = (PLANNING_EFFORT, DEV_EFFORT)
REQUIRED = ("id", "title", "status")
CREATED_FIELDS = ("created_at", "created", "date")
DEFAULT_STATUS = "draft"
# The rest of a ``name:`` line whose value is empty or null (a comment may follow), up to its line ending.
_BLANK_VALUE = r"""[ \t]*(?:""|''|~|null|Null|NULL)?[ \t]*(?:#[^\r\n]*)?(?=\r?$)"""
REMEDIATION = {
    "id": (
        "Set id to the document's full ID: the file stem of a capability, use case, single-file proposal or PADR"
        " (CAP-<AREA>-<slug>, UC-<slug>, PROP-<slug>, PADR-<slug>), the bundle directory name in a design bundle's"
        " design.md, PROP-<slug> in a bundle's proposal.md and PROP-<slug>-target in its target-docs.md"
    ),
    "title": "Set title to the document's title",
    "status": "Set status to the document's lifecycle status (planned, active or retired for a Living Spec document)",
}
LIVING_VALUES = " | ".join(LIVING_SPEC_STATUSES)
# Legacy Living Spec values the fix rewrites, by their trimmed lower-cased form (``CAP-GOV-spec-rules`` 3.5 rule 2);
# ``draft`` and ``proposed`` are reported for a hand choice instead (rule 1).
LEGACY_TARGETS = {"deprecated": RETIRED, **{value: value for value in LIVING_SPEC_STATUSES}}
HAND_CHOSEN = ("draft", "proposed")
# A top-level ``status:`` line: its value (plain or quoted scalar) and an optional trailing comment.
_STATUS_LINE = re.compile(
    r"""^(?P<key>status[ \t]*:[ \t]*)(?P<value>"[^"\r\n]*"|'[^'\r\n]*'|[^#\r\n]*?)(?P<rest>[ \t]*(?:#[^\r\n]*)?)(?=\r?$)""",
    re.M,
)


def _blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _bundle_name(path: str, registered: tuple[Namespace, ...]) -> str | None:
    """The bundle directory name of the anchor of an ``area-bundle`` kind at ``path``
    (``<root>/system/designs/<area>/DESIGN-<slug>/design.md``), or ``None`` for any other path."""
    local = previous_path(living_path(path, namespaces=registered)).split("/")
    if len(local) != 5 or local[0] != "docs":
        return None
    for row in definitions():
        if row.bundled and row.directory == local[1] and local[4] == row.layout_anchor:
            return local[3]
    return None


def _default_title(path: str, registered: tuple[Namespace, ...]) -> str:
    """The title the fix writes when the document has no H1: the bundle directory name of a bundle anchor, else the
    file stem."""
    return _bundle_name(path, registered) or Path(path).stem


def _derived_id(path: str, registered: tuple[Namespace, ...] = ()) -> str | None:
    """The ID the workspace-relative ``path`` of a checked file requires, or ``None`` when its path derives none.

    A capability or use case declares its file stem, a bundle anchor (``designs/<area>/DESIGN-<slug>/design.md``) its
    bundle directory name. Under ``docs/work/proposals/``: ``PROP-<slug>.md`` and ``PROP-<slug>/decisions/PADR-<name>.md``
    their stems, ``PROP-<slug>/proposal.md`` ``PROP-<slug>`` and ``PROP-<slug>/target-docs.md``
    ``PROP-<slug>-target``; any other file there derives none."""
    stem = Path(path).stem
    if not path.startswith(f"{PROPOSALS}/"):
        return _bundle_name(path, registered) or stem
    parts = path.removeprefix(f"{PROPOSALS}/").split("/")
    if len(parts) == 1:
        return stem if stem.startswith("PROP-") else None
    bundle = parts[0]
    if not bundle.startswith("PROP-"):
        return None
    if len(parts) == 2:
        return {PROPOSAL_FILE: bundle, TARGET_DOCS: f"{bundle}-target"}.get(parts[1])
    if len(parts) == 3 and parts[1] == "feedback":
        return f"FB-{stem}"
    if len(parts) == 3 and parts[1] == "decisions" and stem.startswith("PADR-"):
        return stem
    return None


def _problems(ctx: RuleContext, path: str, registered: tuple[Namespace, ...]) -> list[_Problem]:
    """The problems of the checked file at ``path``; ``registered`` maps a namespace roadmap to the global one."""
    try:
        data = ctx.cache.get_frontmatter(path)
    except FrontmatterError as exc:
        return [_Problem(f"frontmatter is malformed: {exc.message}", "Close the block with --- and fix its YAML")]
    if is_knowledge_path(path):
        return list(knowledge_problems(ctx, path, data))
    if data is None:
        return [
            _Problem(
                "document has no YAML frontmatter block (--- ... --- on the first line)",
                f"Add a frontmatter block with id, title and status, or run `{FIX_COMMAND}`",
                fixable=True,
            )
        ]
    problems: list[_Problem] = []
    for name in REQUIRED:
        value = data.get(name)
        if _blank(value):
            fixable = name != "id" or _derived_id(path, registered) is not None
            remediation = f"{REMEDIATION[name]}, or run `{FIX_COMMAND}`" if fixable else REMEDIATION[name]
            problems.append(
                _Problem(f"frontmatter is missing the required field '{name}'", remediation, fixable=fixable)
            )
        elif not isinstance(value, str):
            problems.append(_Problem(f"frontmatter field '{name}' must be a string", REMEDIATION[name]))
    local = previous_path(living_path(path, namespaces=registered)).split("/")
    row = by_prefix(str(data.get("id", "")))
    located = role_row(local[1]) if len(local) > 1 and local[0] == "docs" else None
    located_living = _living_row(local)
    role = located or (row if row is not None and row.kind in ROLE_KINDS else None)
    living = located_living or (row if row is not None and row.living_spec else None)
    if living is not None:
        problems.extend(_living_status(data.get("status"), ctx.cache.read_text(path)))
    if role is not None:
        forbidden = {"proposal", "decomposed_from", "depends_on", "milestone", "supersedes", "superseded_by"}
        if not role.area_scoped:  # the area of an area-scoped role is checked against its directory instead
            forbidden.add("area")
        if not (row is not None and row.entrypoints):
            forbidden.add("entrypoints")
        for field in sorted(forbidden & data.keys()):
            problems.append(
                _Problem(
                    f"frontmatter field '{field}' is inapplicable to this role",
                    f"Remove {field}; use role content or typed related_* references",
                )
            )
        summary = data.get("summary")
        if not isinstance(summary, str) or not summary.strip():
            problems.append(
                _Problem("role summary must be a nonempty string", "Write an English double-quoted summary")
            )
        else:
            block = locate(ctx.cache.read_text(path))
            node = field_node(block.header, "summary") if block else None
            if node is None or not isinstance(node[1], yaml.ScalarNode) or node[1].style != '"':
                problems.append(_Problem("role summary must be double-quoted", "Quote summary with YAML double quotes"))
    if is_proposal_anchor(path):
        for field in EFFORT_FIELDS:
            if field not in data:
                continue
            value = data[field]
            if isinstance(value, str) and value.strip() in EFFORTS:
                continue
            message = (
                f"frontmatter {field} {value!r} is not one of {' | '.join(EFFORTS)}"
                if isinstance(value, str)
                else f"frontmatter field '{field}' must be a string ({' | '.join(EFFORTS)})"
            )
            problems.append(
                _Problem(
                    message,
                    f"Set {field} to one of {' | '.join(EFFORTS)}, or remove the field",
                    line=field_line(ctx.cache.read_text(path), field),
                )
            )
    if living_path(path, namespaces=registered).startswith("docs/work/roadmap/"):
        status = data.get("status")
        if isinstance(status, str) and status.strip() and status not in MILESTONE_STATUSES:
            problems.append(
                _Problem(
                    f"milestone status must be {' | '.join(MILESTONE_STATUSES)}", "Set the milestone lifecycle status"
                )
            )
        if _blank(data.get("created_at")):
            problems.append(
                _Problem("milestone is missing created_at", "Set created_at to its creation date", fixable=True)
            )
    return problems


def _living_row(local: list[str]) -> KindDefinition | None:
    """The Living Spec row whose directory holds the docs-root-relative path ``local``, or ``None``."""
    if len(local) < 3 or local[0] != "docs":
        return None
    return next((row for row in definitions() if row.living_spec and row.directory == local[1]), None)


def _living_status(status: Any, text: str) -> list[_Problem]:
    """The Living Spec vocabulary problem of ``status`` (``CAP-GOV-spec-rules`` section 3.5 rules 1-2); a missing,
    blank or non-string status is reported by the required-field check instead."""
    if not isinstance(status, str) or not status.strip() or status in LIVING_SPEC_STATUSES:
        return []
    normalized = living_status(status) or ""
    line = field_line(text, "status")
    message = f"Living Spec status {status!r} is not {LIVING_VALUES}"
    if normalized in HAND_CHOSEN:
        remediation = (
            f"Set status to planned when the behavior or structure is not built yet, or active when it is built"
            f" ({LIVING_VALUES}); the fix does not choose"
        )
        return [_Problem(message, remediation, line=line)]
    target = LEGACY_TARGETS.get(normalized)
    if target is not None:
        # Fixable only when the fix can rewrite the line (a plain or quoted scalar, not a block scalar).
        if _rewrite_status(text, target) is not None:
            return [_Problem(message, f"Set status to {target} ({LIVING_VALUES}), or run `{FIX_COMMAND}`", True, line)]
        return [_Problem(message, f"Set status to {target} ({LIVING_VALUES})", line=line)]
    return [_Problem(message, f"Set status to one of {LIVING_VALUES}", line=line)]


def _status_target(ctx: RuleContext, path: str, registered: tuple[Namespace, ...]) -> str | None:
    """The status the fix writes over a legacy Living Spec value of the file at ``path``, or ``None``."""
    try:
        data = ctx.cache.get_frontmatter(path)
    except FrontmatterError:
        return None
    if data is None:
        return None
    row = by_prefix(str(data.get("id", "")))
    if _living_row(previous_path(living_path(path, namespaces=registered)).split("/")) is None and not (
        row is not None and row.living_spec
    ):
        return None
    status = data.get("status")
    target = LEGACY_TARGETS.get(living_status(status) or "")
    return target if target is not None and status != target else None


def _rewrite_status(text: str, target: str) -> str | None:
    """``text`` with only the value of its top-level ``status:`` line set to ``target``; ``None`` when the line
    cannot be rewritten safely (no such line, or reparsing shows another change)."""
    try:
        block = locate(text)
        if block is None:
            return None
        original = load_header(block.header)
        header, count = _STATUS_LINE.subn(rf"\g<key>{target}\g<rest>", block.header, count=1)
        if count == 0 or load_header(header) != original | {"status": target}:
            return None
    except FrontmatterError:
        return None
    return text[: block.header_start] + header + text[block.header_end :]


def _directories(registered: tuple[Namespace, ...]) -> list[str]:
    """The ``docs/<directory>`` of every kind the rule checks (its ``format_scope`` in the kind table), then the
    directories of the kinds checked in every docs root under each namespace docs root, in table order; each
    archivable directory is followed by its counterpart in that docs root's archive (``<root>/_archive/<directory>``).
    """
    rows = [row for row in definitions() if row.format_scope is not FormatScope.NONE]
    every_root = [row.grouped_directory for row in rows if row.format_scope is FormatScope.EVERY_ROOT]
    archivable = set(archivable_directories())

    def with_archive(root: str, name: str) -> list[str]:
        return [f"{root}/{name}", *([f"{root}/{ARCHIVE}/{name}"] if name in archivable else [])]

    return [
        *(path for row in rows for path in with_archive("docs", row.grouped_directory)),
        *(path for namespace in registered for name in every_root for path in with_archive(namespace.docs, name)),
    ]


def _scope(ctx: RuleContext, registered: tuple[Namespace, ...]) -> list[str]:
    """Workspace-relative paths of the targeted files the rule checks, by directory (``_directories``), then path."""
    root = ctx.workspace_root
    paths: list[str] = []
    index = document_index(ctx)
    misplaced = misplaced_knowledge(index)
    for directory in _directories(registered):
        if not (root / directory).is_dir():
            continue
        for path in ctx.cache.find_files(root / directory, extensions=(".md",)):
            relative = ctx.cache.relative_name(path)
            if (
                is_document_path(relative)
                and support_of(relative, registered) is None
                and not is_material_path(relative)
                and relative not in misplaced
                and ctx.is_file_targeted(relative)
                and (relative not in index.historical or explicitly_targeted(ctx, relative))
            ):
                paths.append(relative)
    for document in index.documents:
        if (
            document.kind in ROLE_KINDS
            and document.path not in paths
            and not is_knowledge_path(document.path)
            and ctx.is_file_targeted(document.path)
            and support_of(document.path, registered) is None
        ):
            paths.append(document.path)
    return paths


def _workspace_target(ctx: RuleContext, anchor: str) -> str | None:
    """When only a companion changed, report on it if it conflicts with an otherwise valid anchor."""
    if ctx.is_file_targeted(anchor):
        return anchor
    if not ctx.has_targets or any(match_path(pattern, anchor) for pattern in ctx.exclude):
        return None
    prefix = anchor.rpartition("/")[0] + "/"
    companions = [path for path in ctx.changed_files if path.startswith(prefix)]
    if not companions:
        return None
    text = ctx.cache.read_text(anchor)
    if classify_workspace(ctx.workspace_root, anchor, text=text, files=[]).kind not in ("neutral", "adaptive"):
        return None
    for path in companions:
        if classify_workspace(ctx.workspace_root, anchor, text=text, files=[path]).problem:
            return path
    return None


class SpecFormatRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="spec-markdown-frontmatter-check",
            description="Check document frontmatter and knowledge entries and evidence.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        registered = namespaces(ctx)
        invalid = workspace_problems(ctx)
        found = [
            Violation(
                rule_id=self.id,
                file=path,
                line=problem.line,
                message=problem.message,
                remediation=problem.remediation,
                fixable=problem.fixable,
            )
            for path in _scope(ctx, registered)
            if path not in invalid
            for problem in _problems(ctx, path, registered)
        ]
        for path, problem in invalid.items():
            if target := _workspace_target(ctx, path):
                found.append(
                    Violation(
                        rule_id=self.id,
                        file=target,
                        line=field_line(ctx.cache.read_text(path), "approach") if target == path else 1,
                        message=f"invalid workspace: {problem}",
                        remediation="Check the retained anchor and its workflow records before repairing ownership by hand",
                    )
                )
        return found + self._namespace_fields(ctx)

    def _namespace_fields(self, ctx: RuleContext) -> list[Violation]:
        """The bundle anchors whose ``namespace`` is not ``global`` or a registered namespace."""
        known = [GLOBAL, *(namespace.name for namespace in namespaces(ctx))]
        index = document_index(ctx)
        found: list[Violation] = []
        for document in index.documents:
            if (
                not (is_proposal_anchor(unnamespaced(document.path)) or is_spec_anchor(document.path))
                or NAMESPACE_FIELD not in document.frontmatter
            ):
                continue
            if not _namespace_checked(ctx, index, document):
                continue
            value = document.frontmatter[NAMESPACE_FIELD]
            if isinstance(value, str) and value in known:
                continue
            message = (
                f"frontmatter namespace {value!r} is not global or a registered namespace"
                if isinstance(value, str)
                else f"frontmatter field '{NAMESPACE_FIELD}' must be a string"
            )
            found.append(
                Violation(
                    rule_id=self.id,
                    file=document.path,
                    line=field_line(ctx.cache.read_text(document.path), NAMESPACE_FIELD),
                    message=message,
                    remediation=(
                        f"Set namespace to one of {', '.join(known)} (registered in [[tool.docs.namespaces]] of"
                        f" {CONFIG_PATH}), or remove the field to keep the bundle global"
                    ),
                )
            )
        return found

    def fix(self, ctx: RuleContext) -> list[str]:
        require_layout(ctx)
        changed: list[str] = []
        today = date.today().isoformat()
        registered = namespaces(ctx)
        index = document_index(ctx)
        invalid = workspace_problems(ctx)
        for path in _scope(ctx, registered):
            if is_knowledge_path(path) or path in invalid:
                continue
            if path.startswith("specs/") and index.is_historical_path(path):
                continue
            if not any(problem.fixable for problem in _problems(ctx, path, registered)):
                continue
            text = ctx.cache.read_text_strict(path)
            if text is None:
                continue
            updated = _fixed(text, _default_title(path, registered), _derived_id(path, registered), today)
            target = _status_target(ctx, path, registered)
            if target is not None:
                updated = _rewrite_status(updated if updated is not None else text, target) or updated
            if updated is not None and updated != text:
                ctx.cache.write_text(path, updated, dry_run=ctx.dry_run)
                changed.append(path)
        return changed


def _namespace_checked(ctx: RuleContext, index: DocumentIndex, document: Document) -> bool:
    """Whether the ``namespace`` of ``document`` is checked: it is reportable, or the run targets the namespace
    registry (``.devkit/config.toml``) and the document is current and not excluded."""
    if reportable(ctx, index, document):
        return True
    if not explicitly_targeted(ctx, CONFIG_PATH) or index.is_historical(document):
        return False
    return not any(match_path(pattern, document.path) for pattern in ctx.exclude)


def _fixed(text: str, stem: str, document_id: str | None, today: str) -> str | None:
    """``text`` with its missing required fields filled in (``id`` only when ``document_id`` is set, ``title``
    defaulting to ``stem``); ``None`` when its frontmatter cannot be fixed."""
    row = by_prefix(document_id) if document_id else None
    default_status = row.default_status if row is not None else DEFAULT_STATUS
    try:
        block = locate(text)
    except FrontmatterError:
        return None
    if block is None:
        start = 1 if text.startswith(BOM) else 0
        newline = "\r\n" if text.split("\n", 1)[0].endswith("\r") else "\n"
        values = {"id": document_id, "title": _h1_title(text[start:]) or stem, "status": default_status}
        values = {name: value for name, value in values.items() if value is not None} | {"created_at": today}
        header = "".join(_line(name, value) + newline for name, value in values.items())
        return f"{text[:start]}---{newline}{header}---{newline}{newline}{text[start:]}"
    header = block.header
    try:
        data = load_header(header)
    except FrontmatterError:
        return None
    defaults = {"id": document_id, "title": _h1_title(text[block.end :]) or stem, "status": default_status}
    missing = {name: value for name, value in defaults.items() if value is not None and _blank(data.get(name))}
    if not missing and not (document_id and document_id.startswith("MS-") and _blank(data.get("created_at"))):
        return None
    if (document_id and document_id.startswith("MS-") and _blank(data.get("created_at"))) or all(
        _blank(data.get(name)) for name in CREATED_FIELDS
    ):
        missing["created_at"] = today
    newline = block.newline or "\n"
    for name, value in missing.items():
        line = _line(name, value)
        if name not in data:
            if header and not header.endswith("\n"):
                header += newline
            header += line + newline
            continue
        blank_line = re.compile(rf"^{re.escape(name)}[ \t]*:{_BLANK_VALUE}", re.M)
        header, count = blank_line.subn(line.replace("\\", r"\\"), header, count=1)
        if count == 0:
            return None
    return text[: block.header_start] + header + text[block.header_end :]


def _line(name: str, value: str) -> str:
    """``name: value``; ``created_at`` is written as a plain YAML date, every other value as a string."""
    return f"{name}: {value if name == 'created_at' else scalar(value)}"


def _h1_title(body: str) -> str:
    """The first ``# `` heading of ``body`` without a leading ``[...]`` (``# [ID] Title`` gives ``Title``)."""
    for line in body.split("\n"):
        stripped = line.strip()
        if stripped.startswith("# "):
            title = stripped[2:].strip()
            if title.startswith("[") and "]" in title:
                title = title[title.index("]") + 1 :].strip()
            return title
    return ""
