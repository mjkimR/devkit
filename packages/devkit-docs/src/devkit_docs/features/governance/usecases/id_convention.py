"""``RULE-id-convention``: identifiers are slugs derived from the document's path, never dates or sequence numbers.

Checks the identifier targets:

- knowledge pages and topic glossaries under ``reference/knowledge/`` at each docs root. Check the declared
  identity, page name and local glossary keys without fixing them. A reserved materials topic gets a path error only;
- ADRs at ``docs/direction/decisions/<YYYY-MM>/<YYYYMMDD>-<slug>.md`` (``ADR-<slug>``);
- spec bundle files at ``specs/<YYYY-MM>/<YYYYMMDD>-<slug>/{spec,plan,tasks,reconcile}.md`` (``SPEC-``, ``PLAN-``,
  ``TASKS-``, ``REC-<slug>``; a reconcile file declares ``reconcile_id``);
- feedback at ``specs/<YYYY-MM>/<YYYYMMDD>-<slug>/feedback/<slug>.md`` or
  ``specs/<YYYY-MM>/feedback/<YYYYMMDD>-<slug>.md`` (``FB-<slug>``);
- Living Spec documents, whose ID is the file stem: ``docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md``,
  ``docs/behavior/usecases/<area>/UC-<slug>.md``, ``docs/behavior/ux/<area>/UX-<slug>.md``, ``docs/system/domain/<area>/DOMAIN-<slug>.md``,
  ``docs/direction/invariants/<area>/INV-<slug>.md`` (a slug led by a word)
  (each with ``area: <area>``), ``docs/system/architecture/ARCH-[<NN>[-<n>]-]<slug>.md`` (``NN`` an arc42 chapter other
  than 09 and 12) and ``docs/reference/operations/OPS-<slug>.md``; a design is the bundle directory
  ``docs/system/designs/<area>/DESIGN-<slug>/`` whose ``design.md`` anchor declares the directory name as its ID and
  ``area: <area>``. The formal role grammars (design, domain, operations, invariant) follow the kind table's layout.

Formal role support (``role_artifacts``) is checked by path: every other file of a design bundle, at any depth, is
ID-free support that names its parent; identified Markdown inside a bundle (a nested bundle anchor included) is a stray
to promote to a peer bundle, and a bundle without its anchor is an orphan. Domain and operations support lives under
``<ID>/artifacts/`` beside the document, where a ``README.md`` is supporting Markdown too; ``README.md`` stays exempt in
area directories and bundles. A non-Markdown file under a role directory that fits no document or support path of
its kind (one left at the flat ``<ID>/artifacts/`` path of an area kind among them) is reported off the convention.

A target is reported for a path off the convention (and then nothing else), a missing frontmatter, an ``id`` /
``reconcile_id`` or ``area`` other than the path requires (fixable), a first H1 opened by an ``[ID]`` or `` `ID` ``
token other than the ID (fixable; in a spec bundle file the token may follow a leading ``<label>: ``, and a plan,
tasks or reconcile heading may also name its ``SPEC-<slug>``; an ID later in the heading is a reference, never the
document's own), in any target but a spec bundle file (feedback included, in a bundle or not) a first H1 that does
not open with an ID token but names one of the document's own kind (``# Capability [CAP-X-old] Title``; reported, not
fixed), and an ADR, spec or Living Spec ID that another target's path also derives. Every Markdown file under ``docs/`` (except ``docs/reference/materials/`` and the remark
stores) and ``specs/`` is reported for a date- or number-based reference (``ADR-0006``,
``SPEC-20261006``, ``UC-010``, ``CAP-HARN-007``, ``ARCH-06``) in its frontmatter or prose; code, HTML comments and
escapes are skipped, link labels and targets are not.

Fields are read line by line as written (a top-level ``id:`` / ``area:`` line, without a trailing YAML comment), so a
header YAML rejects is still checked. The fix sets the ``id`` / ``reconcile_id`` and ``area`` lines (inserting a
missing one, keeping a trailing comment) and the heading token, never moves a file, never renames a duplicate slug
and never rewrites a reference; it skips completed spec bundles, their feedback aside (within the targets, when the
run names any).

A namespace docs root (``docs/packages/<name>/``, registered in ``[[tool.docs.namespaces]]``) holds Living Spec
documents under the same conventions: ``docs/packages/<name>/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md`` is checked as
``docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md``, and so on. IDs stay repository-wide, so a slug a package shares
with ``docs/`` or another package is a duplicate. A package's ``materials/`` directory is skipped like
``docs/reference/materials/``.

Each docs root's archive (``<root>/_archive/``, ``CAP-DOCS-document-model#logical-path``) holds retired Living Spec
documents under their kind directories. A file under ``<root>/_archive/<directory>/`` for a Living Spec directory is a
target judged on its logical path (the path without ``_archive/``): the same grammar, area, heading, support and
duplicate-ID findings and fixes as the same file in place, reported at its physical path, whose location the path
remediations name. Placement by status is checked in addition to every other finding, and never fixed: a Living Spec
document whose status (trimmed, lower-cased) is ``retired`` outside its root's archive, or ``planned`` or ``active``
inside it, is reported with the expected physical path across the archive boundary (a design bundle by its anchor).
An indexed document under ``<root>/_archive/`` outside the archivable directories (``docs/_archive/direction/decisions/...``,
``docs/_archive/packages/<name>/...``) is misplaced under the archive.

Milestones (``CAP-DOCS-document-model#milestone-archive-placement``) are read from each docs root's ``work/roadmap/``
and ``_archive/work/roadmap/``. A nested archive is a path issue only. A done or dropped milestone outside
``<root>/_archive/work/roadmap/`` and a planned or active one under the archive keep their other checks and are reported,
never fixed, with the expected physical path (``<root>/_archive/work/roadmap/MS-<slug>.md`` or
``<root>/work/roadmap/MS-<slug>.md``); any other location is a path issue. A milestone's placement, path and duplicate-ID
findings are reported whenever the file is among the run's targets, though it is historical
(``CAP-GOV-spec-rules#milestone-placement-errors``); its other findings, like every historical file's, only when the
run names it.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import suppress
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import FrontmatterBlock, locate, set_field, trailing_comment
from devkit_dist.base.docs_layout import grouped_path, previous_path

from devkit_docs.features.documents import (
    ARCHIVE,
    MILESTONE_ARCHIVED_STATUSES,
    MILESTONE_CURRENT_STATUSES,
    RETIRED,
    Kind,
    KindTableError,
    VisibleLine,
    archivable_directories,
    archive_counterpart,
    archive_root,
    definition,
    definitions,
    in_remark_store,
    living_status,
    logical_path,
    milestone_path_valid,
    visible_lines,
)
from devkit_docs.features.documents.models.ids import is_knowledge_topic, is_word_led_slug, legacy_references, word_led
from devkit_docs.features.documents.models.markdown import body_start
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.repositories.index import LOCAL_NOTES, is_document_file
from devkit_docs.features.documents.services.namespaces import docs_roots, living_path
from devkit_docs.features.governance import (
    FIX_COMMAND,
    document_index,
    explicitly_targeted,
    namespaces,
    workspace_problems,
)
from devkit_docs.features.governance.services.documents import (
    field_line,
    is_knowledge_path,
    is_reserved_knowledge_path,
    misplaced_knowledge,
    require_layout,
)
from devkit_docs.features.governance.services.knowledge import glossary_entries
from devkit_docs.features.governance.services.role_artifacts import (
    BUNDLE_STRAY,
    ROLE_KINDS,
    artifact_parent,
    artifact_state,
    off_grammar,
    role_rows,
    stray_remediation,
)

RULE_ID = "RULE-id-convention"
type Add = Callable[..., None]

_DATED_NAME = re.compile(r"^(\d{8})-([a-z0-9]+(?:-[a-z0-9]+)*)$", re.ASCII)
_MONTH_NAME = re.compile(r"^(\d{4})-(\d{2})$", re.ASCII)
_CAP_STEM = re.compile(r"^CAP-([A-Z0-9]+)-([a-z0-9]+(?:-[a-z0-9]+)*)$", re.ASCII)
_ARCH_STEM = re.compile(r"^ARCH-(?:(\d{2})(?:-([1-9]))?-)?([a-z0-9]+(?:-[a-z0-9]+)*)$", re.ASCII)
# Header lines, read as written; the value excludes surrounding blanks and a CR line ending.
_ID_LINE = re.compile(r"^(id|reconcile_id):[ \t]*(.*?)[ \t]*(?=\r?$)", re.MULTILINE)
_AREA_LINE = re.compile(r"^area:[ \t]*(.*?)[ \t]*(?=\r?$)", re.MULTILINE)

_SPEC_FILES = {"spec.md": "SPEC", "plan.md": "PLAN", "tasks.md": "TASKS", "reconcile.md": "REC"}
# arc42 chapters that may hold a numbered ARCH document; 09 (decisions) and 12 (glossary) live elsewhere.
_ARCH_CHAPTERS = frozenset({"01", "02", "03", "04", "05", "06", "07", "08", "10", "11"})
_REFERENCE_REMEDIATION = (
    "Reference documents by slug identifier (ADR-{slug}, SPEC-{slug}, CAP-{AREA}-{slug}, UC-{slug}, ARCH-{NN}-{slug}),"
    " written `FULL-ID` in prose"
)
_DATED_REMEDIATION = (
    f"Move the file to {{YYYY-MM}}/{{YYYYMMDD}}-{{slug}} with the decision or start date, then run `{FIX_COMMAND}`"
)
# The path remediation of each identifier target kind outside the Living Spec, whose targets this rule builds itself
# (``_targets``); a Living Spec kind takes ``_LIVING_REMEDIATION``. A kind with neither raises.
_PATH_REMEDIATIONS = {
    Kind.DECISION: _DATED_REMEDIATION,
    Kind.SPEC: _DATED_REMEDIATION,
    Kind.FEEDBACK: _DATED_REMEDIATION,
    Kind.MILESTONE: (
        f"Rename or move the file to MS-{{slug}}.md under docs/work/roadmap/ or docs/packages/<name>/work/roadmap/ of a registered"
        f" namespace for planned/active, or under docs/_archive/work/roadmap/ or docs/packages/<name>/_archive/work/roadmap/ for"
        f" done/dropped (the ID is the file stem), then run `{FIX_COMMAND}`"
    ),
}
_MILESTONE_PATH_ISSUE = (
    "Milestone needs a word-led slug at MS-{slug}.md under docs/work/roadmap/ or docs/packages/<name>/work/roadmap/ of a"
    " registered namespace (planned/active), or under docs/_archive/work/roadmap/ or docs/packages/<name>/_archive/work/roadmap/"
    " (done/dropped)"
)
_LIVING_REMEDIATION = (
    f"Rename or move the file to the required path (the ID is the file stem), then run `{FIX_COMMAND}`"
)
_BUNDLE_REMEDIATION = (
    "Rename or move the bundle to the required path (the ID is the bundle directory name, the document its {anchor}),"
    f" then run `{FIX_COMMAND}`"
)
_CURRENT_STATUSES = frozenset({"planned", "active"})
_PLACEMENT_ARCHIVED = 'Status "{status}" requires the archive: expected {expected}'
_PLACEMENT_CURRENT = 'Status "{status}" requires a location outside the archive: expected {expected}'
_PLACEMENT_REMEDIATION = (
    "Move the {moved} to {destination} with `git mv` in the change that sets the status, repairing its links there, or"
    f" correct the status; `{FIX_COMMAND}` never moves a file"
)
_ARCHIVE_DIRECTORY_ISSUE = "document is misplaced under the archive {archive}/, which holds only {directories}"
_ARCHIVE_DIRECTORY_REMEDIATION = (
    "Move the file with `git mv` to its kind's location under {root}/ (a retired Living Spec document to"
    f" {{archive}}/<kind directory>/), or remove it; `{FIX_COMMAND}` never moves a file"
)


@dataclass(frozen=True, slots=True)
class _Tokens:
    """The heading ID token patterns over the prefixes of the kinds whose first H1 carries one (``heading_token``).

    The document's own ID token opens its first H1 (``# [ID] Title`` or ``# `ID` Title``); in a spec bundle file it
    may follow a leading label (``# Technical Plan: `SPEC-<slug>` Title``). An ID later in the heading is a
    reference."""

    heading: re.Pattern[str]
    labelled: re.Pattern[str]
    any: re.Pattern[str]


@cache
def _token_patterns(prefixes: tuple[str, ...]) -> _Tokens:
    token = rf"(?P<token>(?:\[|`)(?P<id>(?:{'|'.join(prefixes)})-[^\]`]+)(?:\]|`))"
    return _Tokens(
        heading=re.compile(rf"^#[ \t]+{token}"),
        labelled=re.compile(rf"^#[ \t]+(?:[^`\[\]:\r\n]+:[ \t]+)?{token}"),
        any=re.compile(token),
    )


def _tokens() -> _Tokens:
    """The heading token patterns of the current kind table."""
    return _token_patterns(tuple(row.prefix for row in definitions() if row.heading_token))


def _living_kinds() -> tuple[Kind, ...]:
    """The Living Spec kinds, in table order."""
    return tuple(row.kind for row in definitions() if row.living_spec)


def _path_remediation(kind: Kind) -> str:
    """The remediation of a target of ``kind`` off its path convention; ``KindTableError`` for a kind without one."""
    row = definition(kind)
    if row.living_spec:
        return _BUNDLE_REMEDIATION.format(anchor=row.layout_anchor) if row.bundled else _LIVING_REMEDIATION
    remediation = _PATH_REMEDIATIONS.get(kind)
    if remediation is None:
        raise KindTableError(f"kind {kind} has no path remediation in {RULE_ID}")
    return remediation


@dataclass(frozen=True, slots=True)
class _Target:
    """An identifier target: ``kind`` is ``SPEC`` for every spec bundle file; ``expected_id`` and ``slug`` are set
    when ``path_issue`` is empty; ``expected_area`` is the parent directory of a capability or use case; ``docs_root``
    is the directory holding a Living Spec document's kind directory (``docs``, a namespace's
    ``docs/packages/<name>`` or the archive ``<root>/_archive`` of either), the location its remediations name;
    ``placement`` is the expected physical path of a document whose location disagrees with its status."""

    path: str
    kind: Kind
    field: str = "id"
    slug: str = ""
    expected_id: str = ""
    expected_area: str = ""
    path_issue: str = ""
    docs_root: str = "docs"
    remediation: str = ""  # replaces the kind's path remediation of a ``path_issue``
    placement: str = ""
    status: str = ""  # the trimmed, lower-cased status that decides ``placement``

    def allowed_tokens(self) -> list[str]:
        """The IDs a first H1 token may name."""
        return [f"SPEC-{self.slug}", self.expected_id] if self.kind is Kind.SPEC else [self.expected_id]

    def heading_id(self) -> str:
        """The ID the fix writes into a mismatched heading token."""
        return f"SPEC-{self.slug}" if self.kind is Kind.SPEC else self.expected_id


def _dated(month: str, name: str) -> tuple[str, str]:
    """``(slug, issue)`` of a ``<YYYYMMDD>-<slug>`` name inside a ``<YYYY-MM>`` partition. The first slug segment
    needs a letter, as in a Living Spec slug: ``20261014-2024-budget`` would give ``ADR-2024-budget``, which reads as
    the retired number-based ``ADR-2024``."""
    match = _DATED_NAME.match(name)
    if match is None or not word_led(match.group(2)):
        return "", (
            "name must be {YYYYMMDD}-{slug} with a kebab-case slug whose first segment has a letter"
            f" (not a date or sequence number): {name}"
        )
    partition = _MONTH_NAME.match(month)
    if partition is None or partition.group(1) + partition.group(2) != match.group(1)[:6]:
        return match.group(2), f'month partition "{month}" does not match date prefix "{match.group(1)}"'
    return match.group(2), ""


def _stem(path: str) -> str:
    return path.rsplit("/", 1)[-1].removesuffix(".md")


def _decision(path: str) -> _Target:
    parts = previous_path(path).split("/")
    if len(parts) != 4:
        issue = "ADR must be stored at docs/direction/decisions/{YYYY-MM}/{YYYYMMDD}-{slug}.md"
        return _Target(path, Kind.DECISION, path_issue=issue)
    slug, issue = _dated(parts[2], _stem(path))
    return _Target(path, Kind.DECISION, slug=slug, expected_id="" if issue else f"ADR-{slug}", path_issue=issue)


def _spec_file(path: str, prefix: str) -> _Target:
    parts = previous_path(path).split("/")
    field = "reconcile_id" if prefix == "REC" else "id"
    if len(parts) != 4:
        issue = f"Change Spec must be stored at specs/{{YYYY-MM}}/{{YYYYMMDD}}-{{slug}}/{parts[-1]}"
        return _Target(path, Kind.SPEC, field=field, path_issue=issue)
    slug, issue = _dated(parts[1], parts[2])
    expected = "" if issue else f"{prefix}-{slug}"
    return _Target(path, Kind.SPEC, field=field, slug=slug, expected_id=expected, path_issue=issue)


def _feedback(path: str) -> _Target:
    parts = previous_path(path).split("/")
    name = _stem(path)
    slug, issue = "", ""
    proposal = len(parts) == 5 and parts[:2] == ["docs", "proposals"] and parts[3] == "feedback"
    if len(parts) == 5 and parts[3] == "feedback":
        if proposal:
            if not parts[2].startswith("PROP-") or not is_word_led_slug(parts[2][5:]):
                issue = "proposal feedback must be inside a PROP-{slug} bundle"
        else:
            _, issue = _dated(parts[1], parts[2])
        if not issue:
            if _DATED_NAME.match(name) or not is_word_led_slug(name):
                issue = (
                    "feedback file name must be a kebab-case slug without a date, whose first segment has a letter:"
                    f" {name}"
                )
            else:
                slug = name
    elif len(parts) == 4 and parts[2] == "feedback":
        slug, issue = _dated(parts[1], name)
    else:
        issue = (
            "Feedback must be stored at specs/{YYYY-MM}/{YYYYMMDD}-{slug}/feedback/{slug}.md"
            " or specs/{YYYY-MM}/feedback/{YYYYMMDD}-{slug}.md"
            " or docs/work/proposals/PROP-{slug}/feedback/{slug}.md"
        )
    expected = "" if issue else f"FB-{slug}"
    return _Target(path, Kind.FEEDBACK, slug=slug, expected_id=expected, path_issue=issue)


type _Grammar = Callable[[Callable[..., _Target], list[str], str, str], _Target]


def _capability(target: Callable[..., _Target], parts: list[str], stem: str, docs_root: str) -> _Target:
    if len(parts) != 4:
        return target(
            path_issue=f"Capability must be stored at {docs_root}/capabilities/{{area}}/CAP-{{AREA}}-{{slug}}.md"
        )
    match = _CAP_STEM.match(stem)
    if match is None or not word_led(match.group(2)):
        issue = (
            "file name must be CAP-{AREA}-{slug} with an upper-case area and a kebab-case slug"
            f" that is not a sequence number: {stem}"
        )
        return target(path_issue=issue)
    return target(slug=match.group(2), expected_id=stem, expected_area=parts[2])


def _area_slug(label: str, directory: str, prefix: str) -> _Grammar:
    """The grammar of an area-scoped kind whose file stem is ``<prefix>-<slug>`` under ``<directory>/<area>/``."""
    pattern = re.compile(rf"^{prefix}-([a-z0-9]+(?:-[a-z0-9]+)*)$", re.ASCII)

    def grammar(target: Callable[..., _Target], parts: list[str], stem: str, docs_root: str) -> _Target:
        if len(parts) != 4:
            return target(path_issue=f"{label} must be stored at {docs_root}/{directory}/{{area}}/{prefix}-{{slug}}.md")
        match = pattern.match(stem)
        if match is None or not word_led(match.group(1)):
            issue = f"file name must be {prefix}-{{slug}} with a kebab-case slug that is not a sequence number: {stem}"
            return target(path_issue=issue)
        return target(slug=match.group(1), expected_id=stem, expected_area=parts[2])

    return grammar


def _architecture(target: Callable[..., _Target], parts: list[str], stem: str, docs_root: str) -> _Target:
    if len(parts) != 3:
        return target(path_issue=f"Architecture document must be stored at {docs_root}/architecture/ARCH-{{slug}}.md")
    match = _ARCH_STEM.match(stem)
    if match is None or not word_led(match.group(3)):
        issue = (
            "file name must be ARCH-{slug} or ARCH-{NN}[-{n}]-{slug} with an arc42 chapter number"
            f" and a kebab-case slug: {stem}"
        )
        return target(path_issue=issue)
    chapter = match.group(1)
    if chapter and chapter not in _ARCH_CHAPTERS:
        issue = (
            f'arc42 chapter "{chapter}" is not available for ARCH documents'
            f" (01-08, 10, 11; decisions and glossary have their own directories): {stem}"
        )
        return target(path_issue=issue)
    return target(slug=match.group(3), expected_id=stem)


def _role(label: str, kind: Kind) -> _Grammar:
    """The grammar of a formal role kind, by its layout in the kind table: ``<directory>/<PREFIX>-<slug>.md``
    (``flat``), ``<directory>/<area>/<PREFIX>-<slug>.md`` (``area``) or
    ``<directory>/<area>/<PREFIX>-<slug>/<layout_anchor>`` (``area-bundle``, whose ID is the bundle directory)."""

    def grammar(target: Callable[..., _Target], parts: list[str], stem: str, docs_root: str) -> _Target:
        row = definition(kind)
        prefix, directory = row.prefix, row.directory
        if row.bundled:
            shape = f"{{area}}/{prefix}-{{word-led-slug}}/{row.layout_anchor}"
            size, name = 5, parts[3] if len(parts) == 5 and parts[4] == row.layout_anchor else ""
        elif row.area_scoped:
            shape, size, name = f"{{area}}/{prefix}-{{word-led-slug}}.md", 4, stem
        else:
            shape, size, name = f"{prefix}-{{word-led-slug}}.md", 3, stem
        slug = name.removeprefix(f"{prefix}-")
        if len(parts) != size or not name.startswith(f"{prefix}-") or not is_word_led_slug(slug):
            return target(path_issue=f"{label} must be stored at {docs_root}/{directory}/{shape}")
        return target(slug=slug, expected_id=name, expected_area=parts[2] if row.area_scoped else "")

    return grammar


# The path and stem grammar of each Living Spec kind: every Living Spec row of the kind table needs one.
_LIVING_GRAMMARS: dict[Kind, _Grammar] = {
    Kind.CAPABILITY: _capability,
    Kind.USECASE: _area_slug("Use case", "usecases", "UC"),
    Kind.UX: _area_slug("UX document", "ux", "UX"),
    Kind.ARCHITECTURE: _architecture,
    Kind.DESIGN: _role("Design", Kind.DESIGN),
    Kind.DOMAIN: _role("Domain", Kind.DOMAIN),
    Kind.OPERATIONS: _role("Operations", Kind.OPERATIONS),
    Kind.INVARIANT: _role("Invariant document", Kind.INVARIANT),
}


def _living_spec(path: str, kind: Kind, docs_root: str, registered: tuple[Namespace, ...]) -> _Target:
    """The target of a Living Spec document under ``docs_root``, checked by the path it mirrors under ``docs/``;
    ``KindTableError`` when ``kind`` has no grammar, so no kind is checked under another kind's grammar."""
    grammar = _LIVING_GRAMMARS.get(kind)
    if grammar is None:
        raise KindTableError(f"Living Spec kind {kind} has no path grammar in {RULE_ID}")
    parts = previous_path(living_path(path, namespaces=registered)).split("/")
    area_scoped = definition(kind).area_scoped

    def target(**fields: str) -> _Target:
        if not area_scoped:  # the table decides whether the area segment is checked against ``area:``
            fields.pop("expected_area", None)
        return _Target(path, kind, docs_root=docs_root, **fields)

    found = grammar(target, parts, _stem(path), docs_root)
    if area_scoped and not found.path_issue and not found.expected_area:
        raise KindTableError(f"area-scoped kind {kind} has a path grammar in {RULE_ID} that sets no area")
    return found


def _placement(path: str, status: str | None) -> str:
    """The expected physical path of the document at ``path`` with ``status`` (trimmed, lower-cased) when its
    location disagrees with it (``CAP-DOCS-document-model#archive-placement``, ``#current-placement``), else ``""``."""
    archived = archive_root(path) is not None
    if status == RETIRED and not archived:
        return archive_counterpart(path) or ""
    if status in _CURRENT_STATUSES and archived:
        return logical_path(path)
    return ""


def _milestone(path: str, docs_root: str, status: str | None, registered: tuple[Namespace, ...]) -> _Target:
    """The target of a milestone under ``docs_root``: a path issue off the milestone layout, else its ID and, when
    its location disagrees with its status, the expected physical path (``#milestone-archive-placement``); the legacy
    ``<root>/work/roadmap/_archive/`` has no live owner."""
    stem = _stem(path)
    slug = stem.removeprefix("MS-")
    physical = living_path(path, namespaces=registered, logical=False)
    if physical.startswith("docs/work/roadmap/_archive/"):
        return _Target(
            path,
            Kind.MILESTONE,
            path_issue="milestone is under the previous archive",
            remediation=(
                f"Move it manually to {docs_root}/_archive/work/roadmap/{stem}.md for done/dropped "
                f"or {docs_root}/work/roadmap/{stem}.md for planned/active without overwriting existing files"
            ),
        )
    if not milestone_path_valid(physical):
        return _Target(path, Kind.MILESTONE, slug=slug, path_issue=_MILESTONE_PATH_ISSUE)
    expected = path
    if status in MILESTONE_ARCHIVED_STATUSES:
        expected = f"{docs_root}/{ARCHIVE}/work/roadmap/{stem}.md"
    elif status in MILESTONE_CURRENT_STATUSES:
        expected = f"{docs_root}/work/roadmap/{stem}.md"
    placement = "" if expected == path else expected
    return _Target(
        path,
        Kind.MILESTONE,
        slug=slug,
        expected_id=stem,
        placement=placement,
        status=(status or "") if placement else "",
    )


def _support_target(path: str, kind: Kind, problem: str, registered: tuple[Namespace, ...]) -> _Target:
    """The target of a role support file with ``problem``; a stray inside a bundle names its promotion."""
    stray = problem == BUNDLE_STRAY.format(prefix=definition(kind).prefix, anchor=definition(kind).layout_anchor)
    remediation = stray_remediation(path, registered) if stray else ""
    return _Target(path, kind, path_issue=problem, remediation=remediation)


def _markdown(ctx: RuleContext, directory: str) -> list[str]:
    """Workspace-relative paths of the Markdown files under ``directory``, without hidden files and directories: the
    document index ignores those too (``documents.is_document_path``)."""
    base = ctx.workspace_root / directory
    if not base.is_dir():
        return []
    paths = (ctx.cache.relative_name(path) for path in ctx.cache.find_files(base, extensions=(".md",)))
    return [path for path in paths if not any(part.startswith(".") for part in path.split("/"))]


def _targets(ctx: RuleContext) -> list[_Target]:
    """Every identifier target of the workspace, whatever the run targets, so duplicates are seen across it."""
    targets: list[_Target] = []
    for path in _markdown(ctx, "docs/direction/decisions"):
        if not path.endswith("/README.md") and path not in LOCAL_NOTES:
            targets.append(_decision(path))
    for path in _markdown(ctx, "specs"):
        parts = previous_path(path).split("/")
        if len(parts) >= 2 and parts[-2] == "feedback":
            if parts[-1] != "README.md":
                targets.append(_feedback(path))
        elif parts[-1] in _SPEC_FILES:
            targets.append(_spec_file(path, _SPEC_FILES[parts[-1]]))
    for path in _markdown(ctx, "docs/work/proposals"):
        parts = previous_path(path).split("/")
        if len(parts) >= 5 and parts[3] == "feedback" and not path.endswith("/README.md"):
            targets.append(_feedback(path))
    registered = namespaces(ctx)
    milestone_status = {
        d.path: living_status(d.status) for d in document_index(ctx).documents if d.kind is Kind.MILESTONE
    }
    for docs_root in docs_roots(registered):
        for base in (docs_root, f"{docs_root}/{ARCHIVE}"):
            for path in _markdown(ctx, f"{base}/work/roadmap"):
                if is_document_file(Path(path).name):
                    targets.append(_milestone(path, docs_root, milestone_status.get(path), registered))
    statuses = {d.path: living_status(d.status) for d in document_index(ctx).documents}
    for docs_root in docs_roots(registered):
        for base in (docs_root, f"{docs_root}/{ARCHIVE}"):
            for row in definitions():
                if not row.living_spec:
                    continue
                for path in _markdown(ctx, f"{base}/{row.grouped_directory}"):
                    artifact, problem = artifact_state(ctx, path, registered)
                    if artifact:
                        if problem:
                            targets.append(_support_target(path, row.kind, problem, registered))
                    elif not path.endswith("/README.md") and path not in LOCAL_NOTES:
                        target = _living_spec(
                            path,
                            row.kind,
                            f"{base}/{row.grouped_directory}".rsplit("/", 1)[0],
                            registered,
                        )
                        status = statuses.get(path)
                        placement = _placement(path, status)
                        if placement:
                            target = replace(target, placement=placement, status=status or "")
                        targets.append(target)
    # Binary support needs an owner too; do not read its contents or pretend it has an ID.
    for docs_root in docs_roots(registered):
        for row, base in ((row, base) for row in role_rows() for base in (docs_root, f"{docs_root}/{ARCHIVE}")):
            for candidate in ctx.cache.find_files(ctx.workspace_root / base / row.grouped_directory, extensions=None):
                path = ctx.cache.relative_name(candidate)
                if path.endswith(".md"):
                    continue
                artifact, problem = artifact_state(ctx, path, registered)
                if artifact and problem:
                    targets.append(_support_target(path, row.kind, problem, registered))
                elif (stray := off_grammar(path, registered)) is not None:
                    issue, remediation = stray
                    targets.append(_Target(path, row.kind, path_issue=issue, remediation=remediation))
    covered = {target.path for target in targets}
    archives = [f"{docs_root}/{ARCHIVE}" for docs_root in docs_roots(registered)]
    for document in document_index(ctx).documents:
        if is_knowledge_path(document.path):
            continue
        archive = next((a for a in archives if document.path.startswith(f"{a}/")), None)
        if archive is not None and archive_root(document.path) is None and document.path not in covered:
            issue = _ARCHIVE_DIRECTORY_ISSUE.format(
                archive=archive, directories=", ".join(f"{name}/" for name in archivable_directories())
            )
            remediation = _ARCHIVE_DIRECTORY_REMEDIATION.format(
                root=archive.removesuffix(f"/{ARCHIVE}"), archive=archive
            )
            targets.append(_Target(document.path, document.kind, path_issue=issue, remediation=remediation))
            continue
        if document.kind is Kind.MILESTONE and document.path not in covered:
            targets.append(_Target(document.path, Kind.MILESTONE, path_issue=_MILESTONE_PATH_ISSUE))
        if document.kind in ROLE_KINDS and document.path not in covered:
            targets.append(
                _Target(document.path, document.kind, path_issue="formal role ID is outside its canonical docs root")
            )
    misplaced = misplaced_knowledge(document_index(ctx))
    return [target for target in targets if target.path not in misplaced]


def _knowledge(ctx: RuleContext, files: list[str], reportable: Callable[[str], bool], add: Add) -> None:
    """Check paths before exclusions. Neither a glossary nor a misplaced file derives an identity."""
    row = definition(Kind.KNOWLEDGE)
    roots = docs_roots(namespaces(ctx))
    index = document_index(ctx)
    paths = {path for path in files if is_knowledge_path(path)}
    paths.update(misplaced_knowledge(index))
    form = f"<docs-root>/{row.grouped_directory}/<topic>/"
    remedy = (
        f"Use {form}{row.prefix}-<slug>.md or {form}glossary.md under a registered or global docs root. "
        "Use word-led lowercase slugs, reserve the materials topic and avoid -template.md"
    )

    def valid_id(value: object) -> bool:
        return (
            isinstance(value, str) and value.startswith(f"{row.prefix}-") and is_word_led_slug(value.split("-", 1)[1])
        )

    for path in sorted(paths):
        if not reportable(path):
            continue
        root, _, topic_file = path.partition(f"/{row.grouped_directory}/")
        topic, _, name = topic_file.partition("/")
        glossary = name == "glossary.md"
        if (
            root not in roots
            or not is_knowledge_topic(topic)
            or not is_document_file(name)
            or (not glossary and not valid_id(name.removesuffix(".md")))
        ):
            add(path, 1, f"Invalid knowledge path. Expected {form}{row.prefix}-<slug>.md or glossary.md", remedy)
            continue
        text = ctx.cache.read_text(path)
        try:
            data = ctx.cache.get_frontmatter(path) or {}
        except FrontmatterError:
            data = {}
        declared = data.get("id")
        if not valid_id(declared) or (not glossary and declared != _stem(path)):
            expected = f"{row.prefix}-<slug>" if glossary else _stem(path)
            add(path, field_line(text, "id"), f"Knowledge id must be {expected}", remedy)
        elif isinstance(declared, str):
            owners = [d.path for d in index.by_id.get(declared, ()) if not is_reserved_knowledge_path(d.path)]
            if len(owners) > 1:
                add(
                    path,
                    field_line(text, "id"),
                    f"Identifier {declared} is duplicated across {', '.join(owners)}",
                    "Choose a repository-wide unique knowledge ID and update its citations",
                )
        if glossary:
            entries = glossary_entries(ctx, path, text, declared)
            counts = Counter(entry.key for entry in entries if entry.key)
            for entry in entries:
                if not entry.key or not is_word_led_slug(entry.key):
                    add(
                        path,
                        entry.line,
                        "Invalid or missing glossary key",
                        "Write ## <English name> {#<word-led-slug>}",
                    )
                elif counts[entry.key] > 1:
                    add(
                        path,
                        entry.line,
                        f"Duplicate glossary key {entry.key}",
                        "Choose a unique key within the glossary",
                    )


def _reference_files(ctx: RuleContext) -> list[str]:
    """The Markdown files whose frontmatter and prose must not use date- or number-based references."""
    registered = namespaces(ctx)
    files = [
        path
        for path in _markdown(ctx, "docs")
        if grouped_path(path) == path
        and not living_path(path, namespaces=registered).startswith("docs/reference/materials/")
        and not in_remark_store(path)
    ]
    return files + _markdown(ctx, "specs")


def _block(text: str) -> FrontmatterBlock | None:
    """The frontmatter block; an unclosed one counts as none."""
    try:
        return locate(text)
    except FrontmatterError:
        return None


def _value(raw: str) -> str:
    """A header line's value without its trailing YAML comment (``area: core  # ...``), unquoted."""
    comment = trailing_comment(raw, 0)
    if comment:
        raw = raw[: len(raw) - len(comment)]
    return raw.strip(" \t").strip("\"'")


def _field(header: str, name: str) -> str:
    """The value of the first top-level ``name:`` line (``id``, ``reconcile_id`` or ``area``), unquoted and without
    a trailing comment."""
    if name == "area":
        match = _AREA_LINE.search(header)
        return _value(match.group(1)) if match else ""
    for match in _ID_LINE.finditer(header):
        if match.group(1) == name:
            return _value(match.group(2))
    return ""


def _heading(text: str) -> VisibleLine | None:
    """The first H1 line of the body (the whole text after an unclosed frontmatter) outside code and comments; its
    text is the raw line."""
    try:
        start, first_line = body_start(text)
    except FrontmatterError:
        start, first_line = 0, 1
    for line in visible_lines(text, start=start, first_line=first_line, mask_links=False, keep_id_spans=False):
        if line.text.startswith("# "):
            raw = text[line.offset : line.offset + len(line.text)]
            return VisibleLine(line.number, line.offset, raw)
    return None


def _heading_token(heading: VisibleLine | None, kind: Kind) -> re.Match[str] | None:
    """The ID token that opens ``heading`` (after a leading label in a spec bundle file), naming the document's own
    ID; groups ``token`` (with its delimiters) and ``id``."""
    if heading is None:
        return None
    tokens = _tokens()
    pattern = tokens.labelled if kind is Kind.SPEC else tokens.heading
    return pattern.match(heading.text)


def _same_kind_token(heading: VisibleLine, target: _Target) -> str | None:
    """In any target but a spec bundle file (``spec``, ``plan``, ``tasks``, ``reconcile``; feedback inside a bundle is
    checked), the first ID token in ``heading`` of the document's own kind (``CAP-`` in a capability): the heading
    should open with the document's own ID instead (``# [ID] Title``)."""
    if target.kind is Kind.SPEC:
        return None
    prefix = target.expected_id.split("-", 1)[0] + "-"
    return next(
        (match.group("id") for match in _tokens().any.finditer(heading.text) if match.group("id").startswith(prefix)),
        None,
    )


def _convention_lines(text: str) -> Iterator[VisibleLine]:
    """Frontmatter lines as written, then the body's prose lines with code, comments and escapes blanked."""
    try:
        block = locate(text)
    except FrontmatterError:  # never closed: every line belongs to the frontmatter
        for number, line in enumerate(text.split("\n"), start=1):
            yield VisibleLine(number, 0, line)
        return
    start, first_line = 0, 1
    if block is not None:
        for number, line in enumerate(text[: block.end].split("\n")[: block.body_line - 1], start=1):
            yield VisibleLine(number, 0, line)
        start, first_line = block.end, block.body_line
    yield from visible_lines(text, start=start, first_line=first_line, mask_links=False, keep_id_spans=False)


class IdConventionRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="slug-identifier-convention-check",
            description=(
                "ADR, Change Spec and Feedback documents use slug identifiers in date-partitioned paths, Living Spec"
                " identifiers are their file stems or bundle directory names, and no reference is date- or number-based."
            ),
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
            related=("docs:living-spec-writing",),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        index = document_index(ctx)
        found: list[Violation] = []

        def targeted(path: str) -> bool:
            if not ctx.is_file_targeted(path):
                parent = artifact_parent(path, namespaces(ctx))
                if ctx.snapshot is None or parent not in ctx.snapshot.deleted:
                    return False
                if any(match_path(pattern, path) for pattern in ctx.exclude):
                    return False
            return True

        def current(path: str) -> bool:
            return not index.is_historical_path(path) or explicitly_targeted(ctx, path)

        def reportable(path: str) -> bool:
            return targeted(path) and current(path)

        def add(
            path: str, line: int, message: str, remediation: str, *, column: int = 0, fixable: bool = False
        ) -> None:
            if fixable and path in workspace_problems(ctx):
                fixable = False
                remediation = "Resolve the workspace ownership conflict before correcting the identifier by hand"
            found.append(
                Violation(
                    rule_id=self.id,
                    file=path,
                    line=line,
                    column=column,
                    message=message,
                    remediation=remediation,
                    fixable=fixable,
                )
            )

        targets = _targets(ctx)
        owners: dict[str, list[str]] = {}
        unique = (Kind.DECISION, Kind.MILESTONE, *_living_kinds())
        for target in targets:
            if target.expected_id and (target.kind in unique or target.expected_id.startswith("SPEC-")):
                owners.setdefault(target.expected_id, []).append(target.path)
        for target in targets:
            if not targeted(target.path):
                continue
            if current(target.path):
                self._target(ctx, target, owners, add)
            elif target.kind is Kind.MILESTONE:  # ``CAP-GOV-spec-rules#milestone-placement-errors``
                self._target(ctx, target, owners, add, history=True)
        files = _reference_files(ctx)
        _knowledge(ctx, files, reportable, add)
        for path in files:
            if is_reserved_knowledge_path(path) or not reportable(path):
                continue
            for line in _convention_lines(ctx.cache.read_text(path)):
                for match in legacy_references(line.text):
                    add(
                        path,
                        line.number,
                        f'Date- or number-based identifier reference "{match.group(0)}"',
                        _REFERENCE_REMEDIATION,
                        column=match.start() + 1,
                    )
        return sorted(found, key=lambda v: (v.file, v.line, v.column))

    def _target(
        self, ctx: RuleContext, target: _Target, owners: dict[str, list[str]], add: Add, *, history: bool = False
    ) -> None:
        """Every finding of ``target``; with ``history``, only its placement, path and duplicate-ID findings."""
        path = target.path
        if target.placement:
            self._placement(target, add)
        if target.path_issue:
            add(
                path,
                1,
                f"Invalid partition path: {target.path_issue}",
                target.remediation or _path_remediation(target.kind),
            )
            return
        if not history:
            self._content(ctx, target, add)
        sharing = owners.get(target.expected_id, [])
        if len(sharing) > 1:
            add(
                path,
                1,
                f"Identifier {target.expected_id} is duplicated across {', '.join(sharing)}",
                "Rename one slug; slugs must be unique per document type across all partitions and areas",
            )

    @staticmethod
    def _content(ctx: RuleContext, target: _Target, add: Add) -> None:
        """The frontmatter, area and heading findings of ``target``."""
        path = target.path
        text = ctx.cache.read_text(path)
        workspace = document_index(ctx).workspaces.get(path)
        if workspace and workspace.kind == "adaptive":
            # The classifier verified the ID against the dated path. The entire body is free-form.
            return
        block = _block(text)
        if block is None:
            add(
                path,
                1,
                f"Missing YAML frontmatter; expected {target.field}: {target.expected_id}",
                f"Add a frontmatter block with {target.field}, title and status",
            )
        else:
            declared = _field(block.header, target.field)
            if target.kind in ROLE_KINDS:
                with suppress(FrontmatterError):
                    declared = (ctx.cache.get_frontmatter(path) or {}).get(target.field, "")
            if declared != target.expected_id:
                add(
                    path,
                    1,
                    f'Frontmatter {target.field} is "{declared}" but the path requires "{target.expected_id}"',
                    f"Run `{FIX_COMMAND}` or set {target.field}: {target.expected_id}",
                    fixable=True,
                )
            area = _field(block.header, "area")
            if target.expected_area and area != target.expected_area:
                row = definition(target.kind)
                moved = "the bundle directory" if row.bundled else "the file"
                add(
                    path,
                    1,
                    f'Frontmatter area is "{area}" but the directory requires "{target.expected_area}"',
                    f"Run `{FIX_COMMAND}` or set area: {target.expected_area}"
                    f" (or move {moved} to {target.docs_root}/{row.directory}/{area}/)",
                    fixable=True,
                )
        heading = _heading(text)
        token = _heading_token(heading, target.kind)
        if heading is not None and token is not None and token.group("id") not in target.allowed_tokens():
            add(
                path,
                heading.number,
                f"Heading token [{token.group('id')}] does not match identifier {' or '.join(target.allowed_tokens())}",
                f"Run `{FIX_COMMAND}` or rewrite the heading token to the slug-based identifier",
                fixable=True,
            )
        elif heading is not None and token is None and (named := _same_kind_token(heading, target)) is not None:
            add(
                path,
                heading.number,
                f"Heading does not open with the document's own ID {target.expected_id} but names [{named}]",
                f"Rewrite the heading as `# [{target.expected_id}] <title>`; an ID later in the heading is read as a"
                " reference, so the fix leaves it",
            )
        if target.kind in ROLE_KINDS:
            try:
                metadata = ctx.cache.get_frontmatter(path) or {}
            except FrontmatterError:
                metadata = {}
            expected = f"# [{target.expected_id}] {metadata.get('title', '')}"
            if heading is None or heading.text.rstrip() != expected:
                add(
                    path,
                    heading.number if heading else 1,
                    "Role heading must be # [ID] title matching frontmatter",
                    f"Write {expected}",
                )

    @staticmethod
    def _placement(target: _Target, add: Add) -> None:
        """The non-fixable placement finding of ``target``, naming its expected physical path."""
        expected, row = target.placement, definition(target.kind)
        archived = target.status == RETIRED or target.status in MILESTONE_ARCHIVED_STATUSES
        template = _PLACEMENT_ARCHIVED if archived else _PLACEMENT_CURRENT
        if row.bundled and expected.endswith(f"/{row.layout_anchor}"):
            moved, destination = "bundle directory", f"{expected.rsplit('/', 1)[0]}/"
        elif target.kind in ROLE_KINDS:
            moved, destination = f"file and any {_stem(target.path)}/artifacts/ subtree", expected
        else:
            moved, destination = "file", expected
        add(
            target.path,
            1,
            template.format(status=target.status, expected=expected),
            _PLACEMENT_REMEDIATION.format(moved=moved, destination=destination),
        )

    def fix(self, ctx: RuleContext) -> list[str]:
        require_layout(ctx)
        index = document_index(ctx)
        invalid = workspace_problems(ctx)
        changed: list[str] = []
        for target in _targets(ctx):
            path = target.path
            if target.path_issue or not ctx.is_file_targeted(path) or index.is_historical_path(path):
                continue
            workspace = index.workspaces.get(path)
            if path in invalid or (workspace and workspace.kind == "adaptive"):
                continue
            text = ctx.cache.read_text_strict(path)
            if text is None:
                continue
            block = _block(text)
            updated = text
            heading = _heading(text)
            token = _heading_token(heading, target.kind)
            if heading is not None and token is not None and token.group("id") not in target.allowed_tokens():
                start, end = (heading.offset + offset for offset in token.span("id"))
                updated = updated[:start] + target.heading_id() + updated[end:]
            if block is not None:  # a missing id or reconcile_id becomes the first line, a missing area follows id
                declared = _field(block.header, target.field)
                if target.kind in ROLE_KINDS:
                    with suppress(FrontmatterError):
                        declared = (ctx.cache.get_frontmatter(path) or {}).get(target.field, "")
                if declared != target.expected_id:
                    updated = set_field(updated, target.field, target.expected_id, missing="prepend")
                if target.expected_area and _field(block.header, "area") != target.expected_area:
                    updated = set_field(updated, "area", target.expected_area, missing="prepend", after="id")
            if updated != text:
                ctx.cache.write_text(path, updated, dry_run=ctx.dry_run)
                changed.append(path)
        return changed
