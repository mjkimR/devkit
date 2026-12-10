"""Rewrite what pointed into a handed-off proposal: relative Markdown links and document ID references.

``RelocationPlan`` says where each part of the proposal went. Links are rewritten by devkit's
``devkit_agt.features.rules.relocate_links`` (the plan converted to a ``LinkRelocation``); ID references here. The rewriting
never fails a handoff: a link or reference without a new target, and a file that cannot be read or written, become
``Unresolved`` entries. Every changed file is replaced atomically.

Every Markdown file under ``docs/`` and ``specs/`` is scanned except the proposal itself, directories starting with
``.``, symbolic links, the remark stores (``in_remark_store``), whose files only their author and ``devkit docs
remarks`` change, and the files of completed spec bundles, which record the proposal as it was (their feedback
aside, which stays current). ``rewrite_aliases`` then brings the references of the carried and promoted
documents themselves up to date, as ``RULE-document-reference``'s fixer would.
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

from devkit_agt.features.rules import LineKind, LinkRelocation, relocate_links, scan
from devkit_core.core import FrontmatterError, atomic_write_text
from devkit_core.core.frontmatter import locate
from devkit_docs.base.layout import FEEDBACK
from devkit_docs.features.documents import (
    Document,
    DocumentIndex,
    Reference,
    body_references,
    in_remark_store,
    parse_document,
)
from devkit_docs.features.documents.models.model import is_unit_anchor
from devkit_docs.features.documents.repositories.index import SOURCE_DIRECTORIES
from devkit_docs.features.documents.services.dependencies import target_problem
from devkit_docs.features.documents.services.rewrite import rewrite

LINK = "link"
ID = "id"
PATH = "path"  # a code-span path, relative to the proposal, in a document written from it
AMBIGUOUS = "ambiguous"  # several documents declare the ID, so it is not rewritten
UNREADABLE = "unreadable"
UNWRITABLE = "unwritable"
# Links also report devkit's ``UnresolvedReason`` values: ``unmapped`` (a link into the proposal with no new
# location), ``unreadable`` and ``unwritable``.

_CODE_SPAN_PATH = re.compile(r"`([A-Za-z0-9_.-]+/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]*)`")


@dataclass(frozen=True)
class Rewritten:
    """One rewritten link destination or ID reference at ``path:line`` (workspace-relative)."""

    path: str
    line: int
    kind: str
    old: str
    new: str

    def to_dict(self) -> dict[str, object]:
        return {"path": self.path, "line": self.line, "kind": self.kind, "from": self.old, "to": self.new}


@dataclass(frozen=True)
class Unresolved:
    """A link or ID reference into the proposal left as it was (``line`` ``0`` for a whole file)."""

    path: str
    line: int
    kind: str
    target: str
    reason: str

    def to_dict(self) -> dict[str, object]:
        return {"path": self.path, "line": self.line, "kind": self.kind, "target": self.target, "reason": self.reason}


@dataclass
class RelocationPlan:
    """Absolute paths: the removed ``proposal`` (bundle directory or single file), the new target of a link to the
    bundle directory itself, old file to new file (``exact``), old directory to new directory (``prefixes``), new
    directory to the old one its files were written for (``moved``) and new file to the old file it was written as
    (``moved_files``), so their relative links resolve as written. ``material_files`` are the files of ``materials/``
    merged one by one into an existing materials directory, new file to old file: they resolve their links like
    ``moved_files`` but, like the files under a moved directory, are not documents written from the proposal's prose
    (``rewrite_paths``)."""

    proposal: str
    dir_target: str | None = None
    exact: dict[str, str] = field(default_factory=dict)
    prefixes: dict[str, str] = field(default_factory=dict)
    moved: dict[str, str] = field(default_factory=dict)
    moved_files: dict[str, str] = field(default_factory=dict)
    material_files: dict[str, str] = field(default_factory=dict)

    def contains(self, path: str) -> bool:
        return path == self.proposal or path.startswith(self.proposal + os.sep)

    def relocation(self) -> LinkRelocation[str]:
        """The plan as devkit's ``LinkRelocation``: the proposal is gone, ``dir_target`` is where a link to it
        goes."""
        files = dict(self.exact)
        if self.dir_target:
            files[self.proposal] = self.dir_target
        return LinkRelocation(
            files=files,
            directories=self.prefixes,
            removed=(self.proposal,),
            file_origins={**self.material_files, **self.moved_files},
            directory_origins=self.moved,
        )


@dataclass
class RewriteReport:
    files: list[str] = field(default_factory=list)
    rewritten: list[Rewritten] = field(default_factory=list)
    unresolved: list[Unresolved] = field(default_factory=list)


def completed_bundles(index: DocumentIndex) -> set[str]:
    """Absolute directories of the spec bundles whose ``spec.md`` has ``status: completed``."""
    found = set()
    for document in index.documents:
        parts = document.path.split("/")
        if len(parts) == 4 and parts[0] == "specs" and parts[3] == "spec.md" and document.status.lower() == "completed":
            found.add(str(index.root / "/".join(parts[:3])))
    return found


def markdown_files(root: Path, plan: RelocationPlan, skip: set[str]) -> list[str]:
    """Absolute paths of the Markdown files to scan, sorted.

    ``skip`` holds bundle directories whose files are work history (``completed_bundles``); their ``feedback/``
    directory is scanned all the same, since feedback stays current until a hygiene session settles it. The remark
    stores are never walked: a remark changes only by an authored edit or ``devkit docs remarks``.
    """
    files: list[str] = []
    for name in SOURCE_DIRECTORIES:
        base = root / name
        if base.is_symlink() or not base.is_dir():
            continue
        for current, dirnames, filenames in os.walk(base):
            dirnames[:] = [
                d
                for d in dirnames
                if not d.startswith(".")
                and not os.path.islink(os.path.join(current, d))
                and not plan.contains(os.path.join(current, d))
                and (current not in skip or d == FEEDBACK)
                and not in_remark_store(_display(root, os.path.join(current, d)) + "/")
            ]
            if current in skip:
                continue
            for filename in filenames:
                path = os.path.join(current, filename)
                if filename.endswith(".md") and path != plan.proposal and not os.path.islink(path):
                    files.append(path)
    return sorted(files)


def _display(root: Path, path: str) -> str:
    return Path(os.path.relpath(path, root)).as_posix()


def _read(path: str) -> str:
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def _write(path: str, text: str) -> None:
    """Replace ``path`` atomically, keeping its permission bits (symbolic links are never scanned)."""
    atomic_write_text(Path(path), text)


def rewrite_links(root: Path, files: Iterable[str], plan: RelocationPlan, report: RewriteReport) -> None:
    """Point relative links into the proposal at the new locations; links in moved files keep their targets.

    ``devkit_agt.features.rules.relocate_links`` does the rewriting (atomic replacement of each changed file); a file it cannot
    write is ``unwritable`` and its links are not reported as rewritten.
    """
    result = relocate_links(root, files, plan.relocation())
    report.files.extend(result.files)
    report.rewritten.extend(Rewritten(item.path, item.line, LINK, item.old, item.new) for item in result.rewritten)
    report.unresolved.extend(
        Unresolved(item.path, item.line, LINK, item.target, str(item.reason)) for item in result.unresolved
    )


def _parse(root: Path, path: str) -> Document | None:
    try:
        return parse_document(_display(root, path), _read(path))
    except (OSError, UnicodeDecodeError, FrontmatterError):
        return None


def _body_references(path: str, text: str) -> list[Reference]:
    """The prose references of a file that declares no ID (a README, a material without frontmatter)."""
    block = locate(text)
    start, first_line = (block.end, block.body_line) if block is not None else (0, 1)
    return body_references(text, path=path, start=start, first_line=first_line)


def rewrite_ids(
    root: Path, files: Iterable[str], plan: RelocationPlan, index: DocumentIndex, report: RewriteReport
) -> None:
    """Rewrite references (fields, prose, ``proposal`` provenance) to the IDs of relocated proposal documents.

    The mapping comes from the documents actually written (``plan.exact``: proposal to spec, PADR to ADR, the
    blueprint to its copy, each carried file to its new path), never from slug guesses; every document of the
    proposal is carried somewhere, so each of its IDs maps. A reference written with an alias of a relocated document
    is rewritten exactly like one written with its old ID, to the new canonical ID: the handoff translates the alias
    (``PROP-`` to ``SPEC-``, ``PADR-`` to ``ADR-``), which removes its only declaration. An ID or alias other
    documents declare too is ``ambiguous`` and stays.
    """
    mapping: dict[str, str] = {}
    for old_path, new_path in sorted(plan.exact.items()):
        old, new = _parse(root, old_path), _parse(root, new_path)
        if old is None or new is None:
            continue
        for name in (old.id, *old.aliases):
            others = [d.path for d in index.declares(name) if str(index.root / d.path) not in (old_path, new_path)]
            if others:
                report.unresolved.append(Unresolved(_display(root, old_path), 1, ID, name, AMBIGUOUS))
                continue
            mapping[name] = new.id
    for file in files:
        display = _display(root, file)
        try:
            text = _read(file)
            document = parse_document(display, text)
        except (OSError, UnicodeDecodeError, FrontmatterError):
            report.unresolved.append(Unresolved(display, 0, ID, "", UNREADABLE))
            continue
        refs = [*document.references, *document.provenance] if document else _body_references(display, text)
        updated = rewrite(text, refs, mapping)
        changed: list[Rewritten] = []
        for ref in sorted(refs, key=lambda ref: ref.start):
            new_id = mapping.get(ref.target)
            if new_id is not None and new_id != ref.target:
                changed.append(Rewritten(display, ref.line, ID, ref.target, new_id))
        if updated == text:
            continue
        try:
            _write(file, updated)
        except OSError:
            report.unresolved.append(Unresolved(display, 0, ID, "", UNWRITABLE))
            continue
        report.files.append(display)
        report.rewritten.extend(changed)


def current_id(index: DocumentIndex, document: Document, target: str) -> str | None:
    """The ID ``RULE-document-reference`` would replace ``target`` with in ``document``, or ``None``.

    The same two resolutions as the rule's fixer, through ``DocumentIndex.canonical``: a ``PROP-<slug>`` no document
    declares names the one document ``SPEC-<slug>`` resolves to (the proposal was handed off), and an alias of another
    document names that document's ID. A declared ID, an ambiguous or unknown name and the document's own alias stay.
    """
    slug = target.removeprefix("PROP-")
    if slug != target and not index.declares(target):
        spec = index.canonical(f"SPEC-{slug}")
        if spec is not None:
            return spec[0].id
    found = index.canonical(target)
    if found is None or found[1] is None or found[0].path == document.path:
        return None
    return found[0].id


def rewrite_aliases(root: Path, files: Iterable[str], index: DocumentIndex, report: RewriteReport) -> None:
    """Rewrite references that ``files`` (the documents the handoff carried and promoted) write with a handed-off
    proposal ID or another document's alias to the current ID (``current_id``), so the handoff commit passes
    ``RULE-document-reference``.

    A proposal planned beside a sibling cites the sibling's ``PROP-`` ID; when the sibling was handed off first, the
    carried copy would keep a stale alias. Only reference fields and prose references change, never the
    ``proposal`` provenance field; a unit anchor's ``depends_on`` whose replacement is no valid anchor stays, as in
    the rule's fixer. ``index`` is loaded after the handoff's writes. Each rewrite is reported with kind ``id``.
    """
    for file in files:
        display = _display(root, file)
        try:
            text = _read(file)
            document = parse_document(display, text)
        except (OSError, UnicodeDecodeError, FrontmatterError):
            unreadable = Unresolved(display, 0, ID, "", UNREADABLE)
            if unreadable not in report.unresolved:  # rewrite_ids already reported the file
                report.unresolved.append(unreadable)
            continue
        if document is None:
            continue
        mapping: dict[str, str] = {}
        for ref in document.references:
            new_id = current_id(index, document, ref.target)
            if new_id is None or new_id == ref.target:
                continue
            if ref.field == "depends_on" and is_unit_anchor(document) and target_problem(index, new_id):
                continue
            mapping[ref.target] = new_id
        if not mapping:
            continue
        updated = rewrite(text, document.references, mapping)
        if updated == text:
            continue
        try:
            _write(file, updated)
        except OSError:
            report.unresolved.append(Unresolved(display, 0, ID, "", UNWRITABLE))
            continue
        if display not in report.files:
            report.files.append(display)
        report.rewritten.extend(
            Rewritten(display, ref.line, ID, ref.target, mapping[ref.target])
            for ref in sorted(document.references, key=lambda ref: ref.start)
            if ref.target in mapping
        )


def rewrite_paths(root: Path, files: Iterable[str], plan: RelocationPlan, report: RewriteReport) -> None:
    """Rewrite code-span paths that documents written from a bundle proposal give relative to it.

    The documents the handoff wrote or moved out of the bundle (the carried spec and blueprint, the promoted ADRs,
    moved feedback and other carried files) keep the proposal's prose, where a file of the bundle is often named as a
    code span (`` `decisions/PADR-x.md` ``, `` `materials/notes.md` ``) rather than linked. In their bodies, such a
    span that names a concrete file the handoff relocated becomes the new document's ID in backticks, or else its
    new repository-relative path. Frontmatter, fenced code blocks and spans naming nothing relocated are left as they
    are.
    """
    if not plan.dir_target:
        return
    written = sorted(f for f in files if f in plan.moved_files or plan.moved.get(os.path.dirname(f)) == plan.proposal)
    for file in written:
        display = _display(root, file)
        try:
            text = _read(file)
        except (OSError, UnicodeDecodeError):
            report.unresolved.append(Unresolved(display, 0, PATH, "", UNREADABLE))
            continue
        changed: list[Rewritten] = []
        block = locate(text)
        start, body_line = (block.end, block.body_line) if block is not None else (0, 1)
        lines = text.split("\n")
        for scanned in scan(text, start=start, first_line=body_line):
            if scanned.kind in (LineKind.FENCE, LineKind.CODE):
                continue
            replace = partial(_span_path, root, plan, display=display, number=scanned.number, changed=changed)
            lines[scanned.number - 1] = _CODE_SPAN_PATH.sub(replace, scanned.line)
        if not changed:
            continue
        try:
            _write(file, "\n".join(lines))
        except OSError:
            report.unresolved.append(Unresolved(display, 0, PATH, "", UNWRITABLE))
            continue
        if display not in report.files:
            report.files.append(display)
        report.rewritten.extend(changed)


def _span_path(
    root: Path, plan: RelocationPlan, match: re.Match[str], display: str, number: int, changed: list[Rewritten]
) -> str:
    """The replacement of one code span: the relocated document's ID or new path, recorded in ``changed``."""
    new = _relocated(plan, os.path.normpath(os.path.join(plan.proposal, match.group(1))))
    if new is None or match.group(1).endswith("/") or os.path.isdir(new):
        return match.group()
    document = _parse(root, new) if os.path.isfile(new) else None
    value = document.id if document is not None and document.id else _display(root, new)
    changed.append(Rewritten(display, number, PATH, match.group(1), value))
    return f"`{value}`"


def _relocated(plan: RelocationPlan, old: str) -> str | None:
    """Where the handoff put the proposal file or directory ``old``, or ``None``."""
    if old in plan.exact:
        return plan.exact[old]
    for source, destination in plan.prefixes.items():
        if old == source:
            return destination
        if old.startswith(source + os.sep):
            return destination + old[len(source) :]
    return None
