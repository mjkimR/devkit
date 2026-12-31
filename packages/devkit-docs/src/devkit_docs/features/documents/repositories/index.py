"""The document index of a workspace: every ID-bearing Markdown file under ``docs/`` and ``specs/``.

Every load walks and reads the files; they are the only source of truth.
Files and directories starting with ``.``, ``README.md`` files, sibling ``LOCAL.md`` notes of fixed guides, templates
(``*-template.md``, ``*_template.md``) and the remark stores
(``docs/remarks/``, ``docs/packages/<name>/remarks/``, ``in_remark_store``) are
not documents (``is_document_path``), and the walk skips symbolic links. Scan errors,
unreadable files and malformed frontmatter produce ``DOCS_DOCUMENT_INVALID``
warnings alongside the documents that could be read. IDs and references are repository-wide.

Only the parse of each file is reused, and only for the same path and text:
within a process, so the rules of one run, which each load the index, parse
every file once, and between processes through the parse memo
(``repositories.memo``, ``.devkit/transient/docs/document-index.json``). The ID
and alias maps, ``historical``, the problems and the order are built on every
load.

A document may declare ``aliases``, previous or alternate IDs
(``ADR-document-id-aliases``). ``canonical`` is the one mapping from a written
target to its document: a declared ID always wins, and an alias resolves only
when exactly one document declares it and none has it as its ID. Every lookup
of the index goes through it.

The rules of a capability or invariant document come with its parse (``models.rules``). ``lookup_rule``
resolves ``<document ID>#<slug>`` through ``canonical`` for the document part, then by
slug among that document's rules (``ADR-rule-references``); rules have no aliases.
"""

from __future__ import annotations

import os
import stat
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.core import FrontmatterError, require_libyaml
from devkit_dist.base.docs_layout import GUIDE_PATHS, grouped_path
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_docs.base.errors import (
    DocumentInvalidWarning,
    DuplicateEntryError,
    DuplicateIdError,
    DuplicateRuleError,
    UnresolvedEntryError,
    UnresolvedIdError,
    UnresolvedRuleError,
)
from devkit_docs.base.layout import PROPOSALS, anchor_of, is_proposal_anchor, is_spec_anchor, unnamespaced
from devkit_docs.features.documents.models.ids import is_rule_slug, is_word_led_slug, rule_id, split_citation
from devkit_docs.features.documents.models.kinds import Kind, definition, definitions
from devkit_docs.features.documents.models.milestones import MILESTONE_ARCHIVED_STATUSES
from devkit_docs.features.documents.models.model import BODY, Document, KnowledgeEntry, Reference, Rule
from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.models.parse import parse_document
from devkit_docs.features.documents.models.workspace import Workspace, classify, workflow_record_path
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.repositories.memo import (
    UNSTORABLE_RESULT,
    Entry,
    Invalid,
    MemoError,
    Parsed,
    ParseMemo,
    decode_entry,
    digest,
    encode_entry,
)

SOURCE_DIRECTORIES = ("docs", "specs")
LOCAL_NOTES = tuple(path.removesuffix("README.md") + "LOCAL.md" for path in GUIDE_PATHS)
COMPLETED = "completed"
_PARSED_LIMIT = 20_000
_READ_ONLY = ContextVar("read_only_index", default=False)


@contextmanager
def read_only_index(enabled: bool = True) -> Iterator[None]:
    """Allow memo reuse without writes for all loads in this context, including nested overlays."""
    if not enabled:
        yield
        return
    token = _READ_ONLY.set(True)
    try:
        yield
    finally:
        _READ_ONLY.reset(token)


@dataclass(slots=True)
class _Parse:
    """The parse result of one path and text, and its memo entry once a memo needed it."""

    result: Parsed
    entry: Entry | None = None


_parsed: dict[tuple[str, str], _Parse] = {}


def is_document_file(name: str) -> bool:
    """Whether a file name can hold an indexed document."""
    return name.endswith(".md") and name != "README.md" and not name.endswith(("-template.md", "_template.md"))


def in_source_directory(relative: str) -> bool:
    """Whether a workspace-relative path lies under ``docs/`` or ``specs/`` outside directories starting with ``.``."""
    parts = relative.split("/")
    return len(parts) > 1 and parts[0] in SOURCE_DIRECTORIES and not any(part.startswith(".") for part in parts[1:-1])


def in_remark_store(relative: str) -> bool:
    """Whether a workspace-relative POSIX path lies under a remark store: ``docs/remarks/`` or
    ``docs/packages/<name>/remarks/``. The index never reads these files (``CAP-DOCS-volatile-remarks``)."""
    parts = relative.split("/")
    if len(parts) > 2 and parts[0] == "docs" and parts[1] == "remarks":
        return True
    return len(parts) > 4 and parts[0] == "docs" and parts[1] == "packages" and parts[3] == "remarks"


def in_live_store(relative: str) -> bool:
    """Prune old directories and remarks from live discovery."""
    if not relative.startswith("docs/"):
        return True
    local = unnamespaced(relative)
    return (
        not in_remark_store(relative + "/")
        and grouped_path(relative) == relative
        and not (local + "/").startswith("docs/work/roadmap/_archive/")
    )


# [SHARED: is_document_path topic=documents summary="Tell whether a path can hold an indexed document"]
# [USE_WHEN: "selecting document files from changed or listed paths"]
# [NOT_WHEN: "checking whether a certain ID exists"]
def is_document_path(relative: str) -> bool:
    """Whether a workspace-relative POSIX path can hold an indexed document: a document file under ``docs/`` or
    ``specs/``, with no path component starting with ``.``, outside remark stores and previous kind directories."""
    name = relative.rsplit("/", 1)[-1]
    return (
        is_document_file(name)
        and relative not in LOCAL_NOTES
        and not name.startswith(".")
        and in_source_directory(relative)
        and in_live_store(relative)
    )


def _parse(relative: str, text: str, memo: ParseMemo | None) -> Parsed:
    """The parse result of ``text`` at ``relative``: the in-process one, else the memo's, else a fresh parse."""
    key = (relative, text)
    found = _parsed.get(key)
    text_digest = None
    if found is None:
        if memo is not None:
            text_digest = digest(text)
            found = _reuse(relative, text, text_digest, memo)
        if found is None:
            found = _Parse(_fresh(relative, text))
        if len(_parsed) >= _PARSED_LIMIT:
            _parsed.clear()
        _parsed[key] = found
    if memo is not None:
        if found.entry is None:
            found.entry = encode_entry(text_digest or digest(text), found.result)
        memo.keep(relative, found.entry)
    return found.result


def _reuse(relative: str, text: str, text_digest: str, memo: ParseMemo) -> _Parse | None:
    """The memo's result for ``relative`` when its entry has ``text_digest`` and can be rebuilt."""
    stored = memo.stored(relative)
    if type(stored) is not list or not stored or stored[0] != text_digest:
        return None
    try:
        result = decode_entry(relative, stored)
    except MemoError:
        memo.unusable()
        return None
    if result is UNSTORABLE_RESULT:
        return _Parse(_fresh(relative, text), stored)
    return _Parse(result, stored)  # type: ignore[arg-type]


def _fresh(relative: str, text: str, *, pinned: bool = False) -> Parsed:
    try:
        return parse_document(relative, text, pinned=True) if pinned else parse_document(relative, text)
    except FrontmatterError as exc:
        return Invalid(exc.message)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class ScanWarning(DocumentInvalidWarning):
    """A traversal failure, scoped to the affected subtree when browsing."""

    fix = "Restore access to the reported path and rerun the query"


def _files(
    root: Path, *, records: bool = False, problems: list[DocumentInvalidWarning] | None = None
) -> Iterable[tuple[Path, str]]:
    """Yield ``(path, relative)`` for every document candidate under ``SOURCE_DIRECTORIES``.

    Walks with ``os.scandir``, skipping symbolic links and pruning hidden directories, previous paths and remark stores.
    Directories and files within each directory are traversed in alphabetical order.
    """

    def failed(relative: str, exc: OSError) -> None:
        if problems is None:
            raise exc
        # str(exc) may contain the absolute filename.
        reason = exc.strerror or type(exc).__name__
        problems.append(ScanWarning(f"Cannot scan {relative}: {reason}", target_files=[relative]))

    for directory in SOURCE_DIRECTORIES:
        base = root / directory
        try:
            if not stat.S_ISDIR(base.lstat().st_mode):
                continue
        except FileNotFoundError:
            continue  # Optional root.
        except OSError as exc:
            failed(directory, exc)
            continue
        stack = [(str(base), directory)]
        while stack:
            current_path, current_rel = stack.pop()
            dirs: list[tuple[str, str]] = []
            files: list[tuple[Path, str]] = []
            try:
                with os.scandir(current_path) as it:
                    for entry in it:
                        name = entry.name
                        if name.startswith("."):
                            continue
                        relative = f"{current_rel}/{name}"
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                if in_live_store(relative):
                                    dirs.append((entry.path, relative))
                            elif entry.is_file(follow_symlinks=False) and (
                                is_document_path(relative) or (records and workflow_record_path(relative))
                            ):
                                files.append((Path(entry.path), relative))
                        except OSError as exc:
                            failed(relative, exc)
            except OSError as exc:
                failed(current_rel, exc)
            stack.extend(sorted(dirs, key=lambda d: d[1], reverse=True))
            yield from sorted(files, key=lambda f: f[1])


# The statuses that settle a document of each kind (``ADR-terminal-statuses-are-historical``), lower-cased: such a
# document is historical for browsing and search, whatever bundle holds it, but the rules keep checking it.
# ``TERMINAL_STATUSES`` is the kind table's ``terminal_statuses`` at import, for library callers; ``is_terminal``
# reads the table when it runs.
TERMINAL_STATUSES: dict[Kind, frozenset[str]] = {
    row.kind: row.terminal_statuses for row in definitions() if row.terminal_statuses
}


def in_feedback(path: str) -> bool:
    """Whether the workspace-relative ``path`` is in a spec bundle's ``feedback/`` directory
    (``specs/<YYYY-MM>/<bundle>/feedback/...``): feedback stays current when its bundle completes."""
    parts = path.split("/")
    return len(parts) > 4 and parts[0] == "specs" and parts[3] == "feedback"


@dataclass
class DocumentIndex:
    """``documents`` in path order, ``by_id`` every document declaring an ID, ``by_alias`` every document declaring
    an alias, ``problems`` scan and file warnings, ``historical`` the paths of files of completed or returned
    spec bundles (work history, no longer current), feedback aside: a feedback file stays current until a
    hygiene session settles it, whatever its bundle's status."""

    root: Path
    documents: list[Document] = field(default_factory=list)
    by_id: dict[str, list[Document]] = field(default_factory=dict)
    by_alias: dict[str, list[Document]] = field(default_factory=dict)
    problems: list[DocumentInvalidWarning] = field(default_factory=list)
    historical: set[str] = field(default_factory=set)
    workspaces: dict[str, Workspace] = field(default_factory=dict)

    # The same snapshot as the entry ranges, including reads from an overlay. Never serialized.
    knowledge_text: dict[str, str] = field(default_factory=dict, repr=False)

    @classmethod
    def load(
        cls,
        root: Path,
        *,
        files: Iterable[Path] | None = None,
        read: Callable[[Path], str] = _read,
        namespace_names: set[str] | None = None,
        pinned: bool = False,
    ) -> DocumentIndex:
        """Index the documents under ``root``.

        ``files`` replaces the directory walk (absolute paths, including workflow records for ownership checks)
        and ``read`` the file reader (strict UTF-8; ``UnicodeDecodeError`` and ``OSError`` become problems), so a rule
        run reads through its workspace cache. Only a pinned snapshot may include previous paths.
        A snapshot can supply its own registered ``namespace_names``.

        The load reuses the parse memo of ``root`` when there is one; only a load with neither ``files`` nor
        ``read`` writes it, and only when an entry changed outside ``read_only_index``.
        """
        require_libyaml(source="document index")
        index = cls(root=root.resolve())
        memo = ParseMemo.open(index.root, writes=files is None and read is _read and not _READ_ONLY.get())
        items: Iterable[tuple[Path, str]] = (
            _files(index.root, records=True, problems=index.problems)
            if files is None
            else ((path, path.relative_to(index.root).as_posix()) for path in files)
        )
        anchors: list[tuple[Document, str]] = []
        companions: dict[str, set[str]] = {}
        for path, relative in items:
            layout = grouped_path(relative) if pinned else relative
            if workflow_record_path(layout):
                bundle, directory, name = relative.rsplit("/", 2)
                companions.setdefault(bundle, set()).add(f"{directory}/{name}")
            if not is_document_path(layout):
                continue
            parent, _, name = relative.rpartition("/")
            if parent.startswith("specs/") or unnamespaced(layout).startswith(f"{PROPOSALS}/"):
                companions.setdefault(parent, set()).add(name)
            try:
                text = read(path)
            except (OSError, UnicodeDecodeError) as exc:
                index.problems.append(DocumentInvalidWarning(f"{relative}: {exc}", target_files=[relative]))
                continue
            document = _fresh(relative, text, pinned=True) if layout != relative else _parse(relative, text, memo)
            if isinstance(document, Invalid):
                message = f"{relative}: {document.reason}"
                index.problems.append(DocumentInvalidWarning(message, target_files=[relative]))
            elif document is not None:
                index.add(document)
                if document.kind is Kind.KNOWLEDGE:
                    index.knowledge_text[relative] = text
                if is_spec_anchor(relative) or is_proposal_anchor(unnamespaced(layout)):
                    anchors.append((document, text if document.status == "queued" else ""))
        if memo is not None:
            memo.save()
        index.documents.sort(key=lambda document: document.path)
        history = set()
        for document, text in anchors:
            bundle = document.path.rpartition("/")[0]
            workspace = classify(document, text, companions.get(bundle, ()))
            if workspace.kind in ("adaptive", "neutral"):
                if not index.unique_identity(document):
                    workspace = Workspace("invalid", "workspace ID or alias collision")
                namespace = document.frontmatter.get("namespace", GLOBAL)
                if namespace != GLOBAL:
                    if namespace_names is None:
                        namespace_names = {entry.name for entry in read_docs_config(index.root).namespaces}
                    if namespace not in namespace_names:
                        workspace = Workspace("invalid", "workspace namespace is not registered")
            index.workspaces[document.path] = workspace
            if workspace.problem:
                index.problems.append(
                    DocumentInvalidWarning(f"{document.path}: {workspace.problem}", target_files=[document.path])
                )
            elif is_spec_anchor(document.path) and (
                document.status.lower() == COMPLETED or (workspace.kind == "adaptive" and document.status == "returned")
            ):
                history.add(document.path)
        for document in index.documents:
            if document.kind is Kind.MILESTONE and document.status.lower() in MILESTONE_ARCHIVED_STATUSES:
                index.historical.add(document.path)
            anchor = anchor_of(document.path)
            if anchor in history and not in_feedback(document.path):
                index.historical.add(document.path)
        return index

    def add(self, document: Document) -> None:
        """Index ``document`` under its ID and its aliases (``documents`` keeps insertion order)."""
        self.documents.append(document)
        self.by_id.setdefault(document.id, []).append(document)
        for alias in document.aliases:
            self.by_alias.setdefault(alias, []).append(document)

    def unique_identity(self, document: Document) -> bool:
        """Whether the ID and each alias belong to this document alone."""
        return all(len(self.declares(name)) == 1 for name in (document.id, *document.aliases))

    def is_historical(self, document: Document) -> bool:
        """Work history: a file of a completed or returned spec bundle outside its ``feedback/``, or a done or dropped
        milestone. The rules check these only when they are named as explicit targets."""
        return document.path in self.historical

    def is_historical_path(self, path: str) -> bool:
        """Whether the workspace-relative ``path`` is work history, whether or not it holds a document: a historical
        document's path, or any file outside ``feedback/`` that shares the first three path segments of a historical
        spec bundle file (``specs/<month>/<bundle>``), so an ID-less file of that bundle is history too. A done
        or dropped milestone marks only its own path, so its neighbours and its docs root stay current."""
        if path in self.historical:
            return True
        prefixes = {_prefix(historical) for historical in self.historical if anchor_of(historical) is not None}
        return _prefix(path) in prefixes and not in_feedback(path)

    @contextmanager
    def problems_on_refusal(self) -> Iterator[None]:
        """Attach ``problems`` as ``notices`` to an ``AdvisoryError`` raised inside the block: the documents left out
        while indexing still reach the caller with the refusal (``ARCH-08-1-agent-output`` section 4)."""
        try:
            yield
        except AdvisoryError as exc:
            vars(exc)["notices"] = tuple(self.problems)
            raise

    @staticmethod
    def is_terminal(document: Document) -> bool:
        """Whether the document's own status settles it (``TERMINAL_STATUSES``, trimmed and case-insensitive)."""
        return document.status.strip().lower() in definition(document.kind).terminal_statuses

    def is_browsing_historical(self, document: Document) -> bool:
        """What browsing and search hide unless asked: historical or of a terminal status."""
        return self.is_historical(document) or self.is_terminal(document)

    def canonical(self, written: str) -> tuple[Document, str | None] | None:
        """The one document ``written`` names and the alias used (``None`` for a declared ID); ``None`` when no
        document or several match. A declared ID always wins over an alias."""
        found = self.by_id.get(written)
        if found:
            return (found[0], None) if len(found) == 1 else None
        declared = self.by_alias.get(written, [])
        return (declared[0], written) if len(declared) == 1 else None

    def canonical_id(self, written: str) -> str:
        """The ID of the document ``written`` names, or ``written`` itself when it names none or several."""
        found = self.canonical(written)
        return found[0].id if found is not None else written

    def declares(self, document_id: str) -> list[Document]:
        """Every document declaring ``document_id`` as its ID or as an alias, IDs first."""
        return [*self.by_id.get(document_id, []), *self.by_alias.get(document_id, [])]

    def alias_collisions(self) -> list[tuple[str, list[Document]]]:
        """Each alias another document declares as its ID or that several documents declare, with every document
        involved, in alias order."""
        return [
            (alias, self.declares(alias))
            for alias, declared in sorted(self.by_alias.items())
            if len(declared) > 1 or alias in self.by_id
        ]

    def _names(self, written: str, document: Document) -> bool:
        found = self.canonical(written)
        return found is not None and found[0] is document

    def lookup(self, written: str) -> tuple[Document, str | None]:
        """The one document ``written`` names and the alias used; ``UnresolvedIdError`` or ``DuplicateIdError``
        otherwise."""
        found = self.canonical(written)
        if found is not None:
            return found
        if written in self.by_id:
            declared = self.by_id[written]
            paths = [document.path for document in declared]
            raise DuplicateIdError(f"{len(paths)} documents declare the ID {written}", *paths, target_files=paths)
        declared = self.by_alias.get(written, [])
        if declared:
            paths = [document.path for document in declared]
            raise DuplicateIdError(f"{len(paths)} documents declare the alias {written}", *paths, target_files=paths)
        raise UnresolvedIdError(f"no document has the ID {written}", target_files=[written])

    def resolve(self, document_id: str) -> Document:
        """The one document ``document_id`` names, a declared ID or an alias; ``UnresolvedIdError`` or
        ``DuplicateIdError`` otherwise."""
        return self.lookup(document_id)[0]

    @staticmethod
    def entries_named(document: Document, key: str) -> list[KnowledgeEntry]:
        """Valid declarations of an explicit key in this glossary, in source order."""
        return [entry for entry in document.entries if entry.key == key and entry.valid]

    def lookup_entry(self, written: str) -> tuple[Document, KnowledgeEntry, str | None]:
        """Resolve the document globally before checking its local glossary key."""
        parent, _, key = written.partition("#")
        document, alias = self.lookup(parent)
        found = self.entries_named(document, key)
        if not found:
            reason = f"{document.id} has no entry {key}" if is_word_led_slug(key) else f"Invalid entry key {key!r}"
            raise UnresolvedEntryError(
                reason,
                fix=f"Run {DEVKIT} docs show {document.id} and use the explicit key from a glossary heading",
                target_files=[written],
            )
        if len(found) > 1:
            places = [f"{document.path}:{entry.line}" for entry in found]
            raise DuplicateEntryError(
                f"{len(found)} entries of {document.id} have the key {key}", *places, target_files=places
            )
        return document, found[0], alias

    @staticmethod
    def entry_id(document: Document, entry: KnowledgeEntry) -> str:
        """The canonical address of a resolved glossary entry."""
        return f"{document.id}#{entry.key}"

    def entry_incoming(self, document: Document, key: str | None) -> dict[str, list[Reference]]:
        """Citations of this key on the canonical glossary or one of its resolving aliases."""
        refs = (
            ref
            for group in self.incoming(document.id).values()
            for ref in group
            if ref.entry is not None and ref.entry == key
        )
        return _grouped(refs, lambda ref: ref.source)

    def entry_outgoing(self, document: Document, entry: KnowledgeEntry) -> dict[str, list[Reference]]:
        """Citations inside the entry, including its evidence."""
        return self._extent_outgoing(document, entry)

    @staticmethod
    def rules_named(document: Document, slug: str) -> list[Rule]:
        """The rules of ``document`` whose slug is ``slug``, in document order: one, none, or several (a duplicate)."""
        return [rule for rule in document.rules if rule.slug == slug]

    def lookup_rule(self, written: str) -> tuple[Document, Rule, str | None]:
        """The document and the one rule ``written`` (``<document ID>#<slug>``, the document part an ID or an alias) names,
        and the alias used. The document part fails as ``lookup`` does; then ``UnresolvedRuleError`` for a fragment
        that is not a valid slug or that no rule declares, ``DuplicateRuleError`` when several rules share it."""
        cited = split_citation(written)
        if cited is None:
            raise UnresolvedRuleError(f"{written} is not a rule ID <document ID>#<slug>", target_files=[written])
        document_id, slug = cited
        document, alias = self.lookup(document_id)
        if not is_rule_slug(slug):
            raise UnresolvedRuleError(
                f"{written}: {slug!r} is not a rule slug ([a-z0-9] words joined by '-')", target_files=[written]
            )
        found = self.rules_named(document, slug)
        if not found:
            raise UnresolvedRuleError(f"{document.id} has no rule {slug}", target_files=[written])
        if len(found) > 1:
            places = [f"{document.path}:{rule.line}" for rule in found]
            raise DuplicateRuleError(
                f"{len(found)} rules of {document.id} have the slug {slug}", *places, target_files=places
            )
        return document, found[0], alias

    def rule_incoming(self, document: Document, slug: str) -> dict[str, list[Reference]]:
        """Citations of the rule ``slug`` of ``document`` (its document part written with its ID or a resolving alias,
        the fragment exactly ``slug``), grouped by the ID of the citing document, in ID order."""
        names = {document.id} | {alias for alias in document.aliases if self._names(alias, document)}
        refs = [
            ref for source in self.documents for ref in source.references if ref.rule == slug and ref.target in names
        ]
        return _grouped(refs, lambda ref: ref.source)

    def rule_outgoing(self, document: Document, rule: Rule) -> dict[str, list[Reference]]:
        """The prose references written inside ``rule``'s extent, grouped by canonical target ID, in ID order."""
        return self._extent_outgoing(document, rule)

    def _extent_outgoing(self, document: Document, extent: Rule | KnowledgeEntry) -> dict[str, list[Reference]]:
        refs = [ref for ref in document.references if ref.field == BODY and extent.line <= ref.line <= extent.end_line]
        return _grouped(refs, lambda ref: self.canonical_id(ref.target))

    @staticmethod
    def rule_id(document: Document, rule: Rule) -> str:
        """The canonical ID of ``rule`` of ``document``: ``<document ID>#<slug>``."""
        return rule_id(document.id, rule.slug)

    def outgoing(self, document: Document) -> dict[str, list[Reference]]:
        """``document``'s references grouped by canonical target ID (an alias with its document), in ID order."""
        return _grouped(document.references, lambda ref: self.canonical_id(ref.target))

    def incoming(self, document_id: str) -> dict[str, list[Reference]]:
        """References to the document ``document_id`` names, written with its ID or an alias that resolves to it,
        grouped by the ID of the referencing document, in ID order."""
        found = self.canonical(document_id)
        if found is None:
            names = {document_id}
        else:
            target = found[0]
            names = {target.id} | {alias for alias in target.aliases if self._names(alias, target)}
        refs = [ref for document in self.documents for ref in document.references if ref.target in names]
        return _grouped(refs, lambda ref: ref.source)


def _prefix(path: str) -> str:
    """The first three segments of ``path``."""
    return "/".join(path.split("/")[:3])


def _grouped(refs: Iterable[Reference], key: Callable[[Reference], str]) -> dict[str, list[Reference]]:
    groups: dict[str, list[Reference]] = {}
    for ref in refs:
        groups.setdefault(key(ref), []).append(ref)
    return dict(sorted(groups.items()))
