"""Document indexing and targeting shared by the spec governance rules.

Each rule is a ``BaseRule`` subclass under ``governance/usecases``; the bundle
ships one directory per rule, as devkit's own rules are laid out: ``bundle/rules/<name>/rule.py``, a
thin subclass (``devkit rules`` instantiates only the classes a rule file
defines), and ``guide.md`` beside it (``guide="guide.md"`` resolves relative to
the deployed ``rule.py``). The rule's tests sit in ``tests/test_rule.py`` of
the same folder and deploy with it: they load the folder with
``devkit_agt.features.rules.services.testing.load_rule``, so they exercise the deployed subclass and
this implementation together, and ``devkit rules test`` runs them.
``related`` names the bundle instructions that hold a rule's judgment. The
rules read documents through ``document_index``,
which goes through the run's workspace cache: a Git snapshot run
(``check --staged``, ``--ci``) sees the snapshot, and a fix is seen by the
recheck.

Reporting follows devkit's targeting: a violation is reported for a file only
when ``ctx.is_file_targeted`` accepts it. Completed and returned bundles are
work history except for feedback, checked only when named as explicit targets.

Document namespaces (``[[tool.docs.namespaces]]``) are read with
``namespaces(ctx)``: a namespace docs root ``docs/packages/<name>/`` holds
Living Spec documents under the same conventions as ``docs/``. A malformed
``[tool.docs]`` table is not a violation: ``DocsConfigError`` propagates and
fails the run (``DOCS_CONFIG_INVALID`` with the rule's ID, exit 2), as devkit treats its own
malformed configuration, because no document can be checked against a
namespace registry that cannot be read.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from devkit_agt.features.rules import RuleContext
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import locate
from devkit_dist.base.docs_layout import check_docs_root
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT

from devkit_docs.base.layout import is_proposal_anchor, is_spec_anchor, unnamespaced
from devkit_docs.features.documents import (
    SOURCE_DIRECTORIES,
    Document,
    DocumentIndex,
    Kind,
    definition,
    is_document_path,
)
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.repositories.config import read_docs_config

FIX_COMMAND = f"{DEVKIT} rules fix"
CACHE_KEY = "devkit_docs.document_index"


@dataclass(frozen=True, slots=True)
class FormatProblem:
    message: str
    remediation: str
    fixable: bool = False
    line: int = 1


def _source_files(ctx: RuleContext) -> list[Path]:
    root = ctx.workspace_root
    return [
        path
        for directory in SOURCE_DIRECTORIES
        if (root / directory).is_dir()
        for path in ctx.cache.find_files(root / directory, extensions=(".md", ".yaml", ".yml"))
    ]


def document_index(ctx: RuleContext) -> DocumentIndex:
    """The document index of the run's workspace, read through its cache."""
    root = ctx.workspace_root

    def _load() -> DocumentIndex:
        def read(path: Path) -> str:
            return ctx.cache.read_bytes(path).decode("utf-8")

        return DocumentIndex.load(root, files=_source_files(ctx), read=read)

    return ctx.cache.get_or_compute(CACHE_KEY, _load)


def workspace_problems(ctx: RuleContext) -> dict[str, str]:
    """Invalid anchors, including marked files that could not enter the index for lack of a usable ID."""

    def _load() -> dict[str, str]:
        workspaces = document_index(ctx).workspaces
        problems = {path: workspace.problem for path, workspace in workspaces.items() if workspace.problem}
        for file in _source_files(ctx):
            path = ctx.cache.relative_name(file)
            if path in workspaces or not (is_spec_anchor(path) or is_proposal_anchor(unnamespaced(path))):
                continue
            if not is_document_path(path):
                continue
            try:
                data = ctx.cache.get_frontmatter(path) or {}
            except FrontmatterError as exc:
                problems[path] = f"frontmatter is malformed: {exc.message}"
                continue
            if "approach" in data or data.get("status") in ("queued", "returned"):
                problems[path] = "workspace requires a valid ID and string status"
        return problems

    return ctx.cache.get_or_compute("devkit_docs.workspace_problems", _load)


def field_line(text: str, key: str) -> int:
    """The 1-based line of the first top-level ``key:`` line of ``text``'s frontmatter (core grammar: byte order
    mark, ``---`` or ``...`` closer); 1 when the text has no frontmatter, an unclosed one, or no such line."""
    try:
        block = locate(text)
    except FrontmatterError:
        return 1
    if block is None:
        return 1
    match = re.search(rf"^{re.escape(key)}[ \t]*:", block.header, re.M)
    if match is None:
        return 1
    return text.count("\n", 0, block.header_start + match.start()) + 1


def namespaces(ctx: RuleContext) -> tuple[Namespace, ...]:
    """The document namespaces of the run's workspace; raises ``DocsConfigError`` for a malformed ``[tool.docs]``."""
    return read_docs_config(ctx.workspace_root).namespaces


def require_layout(ctx: RuleContext) -> None:
    """Check only the roots a fix may write, treating each package independently."""
    registered = namespaces(ctx)
    roots: set[str] = set()
    if ctx.has_targets:
        paths = ctx.changed_files
    else:
        roots.update(("docs", *(item.docs for item in registered)))
        # The index can include documents from packages absent from the namespace registry.
        paths = [ctx.cache.relative_name(file) for file in _source_files(ctx)]
    for path in paths:
        if path.startswith("docs/"):
            parts = path.split("/", 3)
            roots.add("/".join(parts[:3]) if len(parts) == 4 and parts[1] == "packages" else "docs")
    for name in sorted(roots):
        check_docs_root(ctx.workspace_root / name)


def explicitly_targeted(ctx: RuleContext, path: str) -> bool:
    """Whether the run named ``path`` as a target (not merely a whole-workspace run)."""
    return ctx.has_targets and path in ctx.changed_files


def reportable(ctx: RuleContext, index: DocumentIndex, document: Document) -> bool:
    """Whether violations in ``document`` are reported: targeted, and current unless explicitly targeted."""
    if not ctx.is_file_targeted(document.path):
        return False
    return not index.is_historical(document) or explicitly_targeted(ctx, document.path)


def is_knowledge_path(path: str) -> bool:
    return unnamespaced(path).startswith(f"docs/{definition(Kind.KNOWLEDGE).grouped_directory}/")


def is_reserved_knowledge_path(path: str) -> bool:
    """Only the path rule checks the reserved topic, even for a package named materials."""
    return unnamespaced(path).startswith(f"docs/{definition(Kind.KNOWLEDGE).grouped_directory}/materials/")


def is_material_path(path: str) -> bool:
    """Keep the free-form exemption outside knowledge, including unrelated materials directories."""
    if "/materials/" not in path:
        return False
    return not is_knowledge_path(path) or is_reserved_knowledge_path(path)


def is_material(document: Document) -> bool:
    return is_material_path(document.path)


def misplaced_knowledge(index: DocumentIndex) -> set[str]:
    """A misplaced knowledge document must never inherit its directory's automatic identity or status fixes."""
    return {
        d.path
        for d in index.documents
        if d.kind is Kind.KNOWLEDGE and not is_knowledge_path(d.path) and not is_material(d)
    }
