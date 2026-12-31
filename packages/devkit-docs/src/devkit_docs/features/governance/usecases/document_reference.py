"""``RULE-document-reference``: documents reference each other by exact, resolvable full IDs.

Milestone membership and external milestone IDs are checked even in history and materials.
Otherwise checks every current document that is not a material (``rules.is_material``), plus the three explicitly declared
typed role relation fields on indexed materials:

- a relation field of the wrong shape, or holding something that is not a full ID, or an ID of the wrong kind
  (``usecases`` and ``related_usecases`` take ``UC``, ``capabilities`` and ``related_capabilities`` ``CAP``, ``spec``
  ``SPEC``, ``plan`` ``PLAN``);
- a reference to an ID no document declares, or that several declare;
- a ``[ID]`` prose reference: the canonical form is `` `ID` `` (fixable);
- a ``PROP-<slug>`` reference after the proposal was handed off to the only ``SPEC-<slug>`` (fixable); in work history
  (``DocumentIndex.is_historical``) such a reference was valid when written and is accepted silently;
- a reference written with another document's alias (fixable), decision records (``ADR``, ``PADR``) included; a
  document mentioning its own alias is not reported;
- a relative Markdown link to a document that has an ID;
- an ID declared by several documents, and a ``PROP-<slug>`` beside a ``SPEC-<slug>`` or a ``SPEC-<slug>`` alias
  (handoff removes the proposal, so the pair is an unfinished handoff or a reused slug);
- identity checks over every targeted document, materials and completed specs included: a malformed ``aliases``
  field, and an alias that another document declares as its ID or that several documents declare;
- in the ID-free steering files (the Markdown files directly in ``docs/reference/background/`` or in a registered namespace's
  ``docs/packages/<name>/reference/background/``, other than ``README.md``), every backtick-quoted ID must resolve and must not be
  an alias, and the Owner cells of the five-column tables of the root and registered namespace ``reference/background/glossary.md`` files likewise; neither
  is added to the reference graph;
- in the quick references (the ID-free Markdown files the ``quick_references`` setting matches, by default
  ``docs/reference/development/``, ``guides/`` package and tool READMEs and ``LOCAL.md`` beside fixed guides), every backtick-quoted ID must resolve, and one
  written with an alias is fixable; they are not added to the reference graph either;
- a knowledge citation whose key does not resolve uniquely on its own glossary;
- a rule citation (``<document ID>#<fragment>``, ``ADR-rule-references``) whose fragment is not a valid slug or whose
  slug the resolved capability declares no rule for, in current documents, steering files and quick references; in
  historical files a stale rule citation is not reported (``ADR-capability-rule-ids`` rule 8).

A rule's marker names no work item and yields no reference, so nothing in it is reported here; the
planned-rule hygiene notices surface a malformed marker (``ADR-bare-planned-markers``).

References resolve through ``DocumentIndex.canonical``: a declared ID always wins, an alias only when exactly one
document declares it. The fix converts ``[ID]`` to `` `ID` ``, rewrites handed-off proposal references to the
canonical spec and alias references to the canonical ID, never the ``proposal``
provenance field, in current documents and quick references only (within the targets, when the run names any). A rule
citation is converted and rewritten whole: the document ID changes, the fragment stays.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field

import yaml
from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path, validate_pattern
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import locate
from devkit_dist.base.docs_layout import grouped_path

from devkit_docs.base.errors import DuplicateEntryError, UnresolvedEntryError
from devkit_docs.base.layout import unnamespaced
from devkit_docs.features.documents import (
    Document,
    DocumentIndex,
    Reference,
    body_references,
    field_node,
    is_id,
    milestone_path_valid,
    relation_prefixes,
)
from devkit_docs.features.documents.models.ids import ID_SOURCE, Kind, is_rule_slug
from devkit_docs.features.documents.models.markdown import visible_lines
from devkit_docs.features.documents.models.model import BODY, is_unit_anchor
from devkit_docs.features.documents.repositories.index import LOCAL_NOTES
from devkit_docs.features.documents.services.dependencies import cycle_members, on_cycles, target_problem
from devkit_docs.features.documents.services.handoff import handed_off
from devkit_docs.features.documents.services.namespaces import docs_roots
from devkit_docs.features.documents.services.rewrite import rewrite
from devkit_docs.features.governance import (
    FIX_COMMAND,
    document_index,
    is_material,
    namespaces,
    reportable,
    workspace_problems,
)
from devkit_docs.features.governance.services.documents import (
    is_material_path,
    is_reserved_knowledge_path,
    require_layout,
)
from devkit_docs.features.governance.services.knowledge import material_source

RULE_ID = "RULE-document-reference"
_MILESTONE_ID = re.compile(rf"(?<![A-Za-z0-9-])(?=MS-){ID_SOURCE}")
_MEMBERSHIP_FIELDS = {"milestone", "proposals"}
# The repository's ID-free quick references: developer references, installation guides and package READMEs.
QUICK_REFERENCES = (
    "docs/reference/development/**/*.md",
    "guides/**/*.md",
    "packages/*/README.md",
    "tools/*/README.md",
    *LOCAL_NOTES,
)
# The relation fields a spec material (``is_material``) may carry and that are checked in it.
_ROLE_FIELDS = frozenset({"related_designs", "related_domains", "related_operations"})
type Add = Callable[..., None]


@dataclass(frozen=True)
class DocumentReferenceSettings:
    quick_references: list[str] = field(default_factory=lambda: list(QUICK_REFERENCES))


def _resolve_problem(index: DocumentIndex, target: str) -> str | None:
    if index.canonical(target) is not None:
        return None
    declared = index.by_id.get(target, [])
    if declared:
        return f"{target} is declared by {len(declared)} documents: {', '.join(d.path for d in declared)}"
    aliased = index.by_alias.get(target, [])
    if aliased:
        return f"{target} is an alias declared by {len(aliased)} documents: {', '.join(d.path for d in aliased)}"
    return f"no document has the ID {target}"


def _written(target: str, fragment: str | None) -> str:
    """The reference as written, including an empty fragment."""
    return target if fragment is None else f"{target}#{fragment}"


def _evidence_source(ref: Reference, line: str) -> bool:
    """Only the first code span after the label can supply the material identity."""
    return not ref.bracket and line[: ref.column - 2].rstrip() == "Evidence:"


def _fragment_problem(index: DocumentIndex, target: str, rule: str | None) -> tuple[str, str] | None:
    """Check the fragment after resolving its parent document."""
    if rule is None:
        return None
    found = index.canonical(target)
    if found is None:
        return None
    if found[0].kind is Kind.KNOWLEDGE:
        address = _written(target, rule)
        try:
            index.lookup_entry(address)
        except (DuplicateEntryError, UnresolvedEntryError) as exc:
            reason = ", ".join((exc.message, *exc.details))
            return (f"{address} does not resolve: {reason}", exc.fix or "Correct the glossary key")
        return None
    if not is_rule_slug(rule):
        return (
            f"rule citation {target}#{rule} has no valid slug ([a-z0-9] words joined by '-')",
            "Cite the rule as <document ID>#<slug>: use the explicit {#<id>} written after its bold name, else derive the"
            " slug from that name by the Rule IDs steps of the capability-writing instruction",
        )
    if not index.rules_named(found[0], rule):
        return (
            f"{found[0].id} declares no rule {rule}",
            "Correct the slug to a rule the document declares; after a rule rename, cite its new ID",
        )
    return None


def _alias_target(index: DocumentIndex, document: Document, target: str) -> str | None:
    """The canonical ID when ``target`` is a resolving alias of another document, else ``None``."""
    found = index.canonical(target)
    if found is None or found[1] is None or found[0] is document:
        return None
    return found[0].id


def _target_paths(path: str, text: str) -> list[tuple[int, int]]:
    """Spans of roadmap file evidence in spec targets. The body and other fields remain subject to the ban."""
    if not path.startswith("specs/") or not path.endswith(("/reconcile.md", "/target-docs.md")):
        return []
    try:
        block = locate(text)
        if block is None:
            return []
        targets = field_node(block.header, "targets")
    except (FrontmatterError, yaml.YAMLError):
        return []
    if targets is None or not isinstance(targets[1], yaml.SequenceNode):
        return []
    spans: list[tuple[int, int]] = []
    for item in targets[1].value:
        if not isinstance(item, yaml.MappingNode):
            continue
        for key, value in item.value:
            if (
                key.value == "file"
                and isinstance(value, yaml.ScalarNode)
                and re.fullmatch(
                    r"docs/(?:packages/[^/]+/)?(?:_archive/)?(?:work/)?roadmap/(?:_archive/)?MS-[a-z0-9-]+\.md",
                    value.value,
                )
            ):
                spans.append((block.header_start + value.start_mark.index, block.header_start + value.end_mark.index))
    return spans


class DocumentReferenceRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="document-reference-check",
            description="Documents reference each other by exact, resolvable full IDs, written as `ID` in prose.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            settings=DocumentReferenceSettings(),
            guide="guide.md",
            related=("docs:living-spec-writing",),
        )

    @staticmethod
    def relocated_markdown_target(ctx: RuleContext, source: str, target: str) -> str | None:
        """Preserve original dated evidence links in completed or returned work outside feedback."""
        if target.startswith("docs/decisions/materials/"):
            target = "docs/" + target.removeprefix("docs/decisions/")
        if (
            source.startswith("specs/")
            and target.startswith("docs/materials/")
            and document_index(ctx).is_historical_path(source)
        ):
            return grouped_path(target)
        return None

    def validate_settings(self, settings: DocumentReferenceSettings) -> None:
        for pattern in settings.quick_references:
            validate_pattern(pattern)

    def knowledge_citations(
        self, ctx: RuleContext, index: DocumentIndex, lost: set[str]
    ) -> Iterator[tuple[str, int, str]]:
        """Current sources of lost addresses, including references outside the document graph."""

        def untouched(path: str) -> bool:
            change = ctx.changes.get(path)
            return (change is None or (change.available and not change.hunks)) and not any(
                match_path(pattern, path) for pattern in ctx.exclude
            )

        for document in index.documents:
            if is_material(document) or index.is_historical(document) or not untouched(document.path):
                continue
            lines: list[str] | None = None
            for ref in document.references:
                if ref.field not in (BODY, "related"):
                    continue
                address = _written(ref.target, ref.entry)
                if address not in lost:
                    continue
                if ref.target.startswith("MAT-"):
                    if document.kind is not Kind.KNOWLEDGE or ref.field != BODY:
                        continue
                    if lines is None:
                        lines = ctx.cache.read_text(document.path).split("\n")
                    line = lines[ref.line - 1]
                    if not _evidence_source(ref, line) or material_source(line) != ref.target:
                        continue
                yield document.path, ref.line, address

        if not any(address.startswith("KN-") for address in lost):
            return
        steering = set(_steering_files(ctx))
        for path in sorted(steering.union(self._quick_references(ctx, index, targeted=False))):
            if not untouched(path) or index.is_historical_path(path):
                continue
            text = ctx.cache.read_text_strict(path)
            if not text:
                continue
            owners = set()
            if path in steering and path.endswith("/glossary.md"):
                for number, _, target in _owners(text):
                    if target in lost:
                        owners.add((number, target))
                        yield path, number, target
            for number, _, target, key in _citations(text):
                address = _written(target, key)
                if address in lost and (number, address) not in owners:
                    yield path, number, address

    def check(self, ctx: RuleContext) -> list[Violation]:
        index = document_index(ctx)
        found: list[Violation] = []

        def add(
            document: Document, line: int, message: str, remediation: str, *, column: int = 0, fixable: bool = False
        ) -> None:
            if is_reserved_knowledge_path(document.path):
                return
            if fixable and document.path in workspace_problems(ctx):
                fixable = False
                remediation = "Resolve the workspace ownership conflict before correcting references"
            found.append(
                Violation(
                    rule_id=self.id,
                    file=document.path,
                    line=line,
                    column=column,
                    message=message,
                    remediation=remediation,
                    fixable=fixable,
                )
            )

        for document_id, declared in sorted(index.by_id.items()):
            if len(declared) > 1:
                paths = ", ".join(d.path for d in declared)
                for document in declared:
                    if ctx.is_file_targeted(document.path):
                        add(
                            document,
                            1,
                            f"{document_id} is declared by {len(declared)} documents: {paths}",
                            "Give each document its own full ID, then update the references to it",
                        )
            slug = document_id.removeprefix("PROP-")
            spec = index.declares(f"SPEC-{slug}") if slug != document_id else None
            if spec:
                for document in declared:
                    if ctx.is_file_targeted(document.path):
                        add(
                            document,
                            1,
                            f"{document_id} shares its slug with SPEC-{slug} ({spec[0].path});"
                            " a proposal and a spec cannot share a slug",
                            "Remove the proposal if it was already handed off, or rename it to an unused slug",
                        )
        self._identity(ctx, index, add)
        self._memberships(ctx, index, add)
        quick = self._quick_references(ctx, index)
        found.extend(self._external_milestones(ctx, index, quick))
        for document in index.documents:
            if not reportable(ctx, index, document) or is_reserved_knowledge_path(document.path):
                continue
            historical = index.is_historical(document)
            material = is_material(document)
            for issue in document.issues:
                field_name = issue.message.split(" ", 1)[0]
                if field_name in _MEMBERSHIP_FIELDS or (material and field_name not in _ROLE_FIELDS):
                    continue
                add(document, issue.line, issue.message, "Use the documented relation field type")
            seen_role_relations: set[tuple[str, str]] = set()
            lines = ctx.cache.read_text(document.path).split("\n") if document.kind is Kind.KNOWLEDGE else []
            for ref in document.references:
                if ref.field == "proposals" or (document.kind is not Kind.MILESTONE and ref.target.startswith("MS-")):
                    continue
                if material and ref.field not in _ROLE_FIELDS:
                    continue
                if (
                    lines
                    and ref.field == BODY
                    and not ref.target.startswith("MAT-")
                    and _evidence_source(ref, lines[ref.line - 1])
                ):
                    add(
                        document,
                        ref.line,
                        f"Evidence requires a material ID, got {ref.target}",
                        "Use the MAT- ID of the raw material",
                        column=ref.column,
                    )
                    continue
                if ref.field in _ROLE_FIELDS:
                    key = (ref.field, index.canonical_id(ref.target))
                    if key in seen_role_relations:
                        add(
                            document,
                            ref.line,
                            f"{ref.field} repeats target {key[1]}",
                            "Keep each canonical target once in the relation list",
                        )
                    seen_role_relations.add(key)
                self._reference(index, document, ref, historical, add)
            if material:
                continue
            for ref in document.provenance:
                if ref.field in {"decomposed_from", "supersedes"} and (
                    not is_id(ref.target) or not ref.target.startswith("PROP-")
                ):
                    add(
                        document,
                        ref.line,
                        f"{ref.field} takes PROP- IDs, got {ref.target!r}",
                        "Use the source proposal ID as provenance",
                    )
            self._links(ctx, index, document, add)
        graph = {
            d.id: [index.canonical_id(ref.target) for ref in d.references if ref.field == "depends_on"]
            for d in index.documents
            if d.kind is Kind.MILESTONE
        }
        milestone_cycles = on_cycles(graph)
        for document in index.documents:
            if document.id in milestone_cycles and reportable(ctx, index, document):
                add(
                    document,
                    1,
                    f"milestone dependency cycle includes {document.id}",
                    "Remove a depends_on edge to break the cycle",
                )
        cyclic = cycle_members(index)
        for document in index.documents:
            if document.id in cyclic and reportable(ctx, index, document):
                add(
                    document,
                    1,
                    f"unit dependency cycle includes {document.id}",
                    "Remove a depends_on edge to break the cycle",
                )
        owners, examined = self._glossary(ctx, index)
        found.extend(owners)
        found.extend(self._steering(ctx, index, examined))
        found.extend(self._quick(ctx, index, quick))
        return found

    def _memberships(self, ctx: RuleContext, index: DocumentIndex, add: Add) -> None:
        """Every proposal has at most one owner across namespaces, including closed milestones."""
        owners: dict[str, set[str]] = {}
        for document in index.documents:
            if document.kind is Kind.MILESTONE:
                for member in document.proposals:
                    owners.setdefault(member, set()).add(document.path)
        for document in index.documents:
            if not ctx.is_file_targeted(document.path):
                continue
            for issue in document.issues:
                if issue.message.split(" ", 1)[0] in _MEMBERSHIP_FIELDS:
                    add(document, issue.line, issue.message, "List proposal IDs only in the milestone's proposals list")
            if document.kind is not Kind.MILESTONE:
                continue
            for ref in document.references:
                if ref.field != "proposals":
                    continue
                declared = index.declares(ref.target)
                if (
                    len(declared) != 1
                    or declared[0].kind is not Kind.PROPOSAL
                    or declared[0].id != ref.target
                    or not is_unit_anchor(declared[0])
                ):
                    add(
                        document,
                        ref.line,
                        f"proposals requires one exact proposal anchor ID, got {ref.target!r}",
                        "Use the current proposal ID or remove the entry if the proposal has left the backlog",
                        column=ref.column,
                    )
                elif len(owners[ref.target]) > 1:
                    paths = ", ".join(sorted(owners[ref.target]))
                    add(
                        document,
                        ref.line,
                        f"{ref.target} belongs to multiple milestones: {paths}",
                        "Keep the proposal in only one milestone's proposals list",
                        column=ref.column,
                    )

    def _external_milestones(self, ctx: RuleContext, index: DocumentIndex, quick: list[str]) -> Iterator[Violation]:
        """Read raw Markdown so code, plain text and unindexed files obey the same reference boundary."""
        milestones = {
            d.path for d in index.documents if d.kind is Kind.MILESTONE and milestone_path_valid(unnamespaced(d.path))
        }
        paths = set(quick) - {".devkit/adaptive-dev.md"}
        for directory in ("docs", "specs"):
            for file in ctx.cache.find_files(ctx.workspace_root / directory, extensions=(".md",)):
                path = ctx.cache.relative_name(file)
                if ctx.is_file_targeted(path) and not is_reserved_knowledge_path(path):
                    paths.add(path)
        for path in sorted(paths - milestones):
            text = ctx.cache.read_text_strict(path)
            if not text or "MS-" not in text:
                continue
            evidence = _target_paths(path, text)
            for match in _MILESTONE_ID.finditer(text):
                if any(start <= match.start() < end for start, end in evidence):
                    continue
                yield Violation(
                    rule_id=self.id,
                    file=path,
                    line=text.count("\n", 0, match.start()) + 1,
                    column=match.start() - text.rfind("\n", 0, match.start()),
                    message=f"milestone ID {match.group()} is valid only in milestone documents",
                    remediation="State the relevant facts here and keep proposal membership in the milestone",
                )

    def _identity(self, ctx: RuleContext, index: DocumentIndex, add: Add) -> None:
        """Alias shape issues and alias collisions, on every targeted document (materials and history included)."""
        for document in index.documents:
            if ctx.is_file_targeted(document.path):
                for issue in document.alias_issues:
                    add(
                        document, issue.line, issue.message, "Declare previous IDs of this document with its own prefix"
                    )
        for alias, involved in index.alias_collisions():
            unique = list({d.path: d for d in involved}.values())
            paths = ", ".join(d.path for d in unique)
            for document in unique:
                if ctx.is_file_targeted(document.path):
                    add(
                        document,
                        1,
                        f"alias {alias} collides: it is declared by {paths}",
                        "Keep the ID or alias on one document only; a declared ID always wins over an alias",
                    )

    def _alias(self, index: DocumentIndex, document: Document, ref: Reference, historical: bool, add: Add) -> None:
        canonical = _alias_target(index, document, ref.target)
        if canonical is None or historical:
            return
        add(
            document,
            ref.line,
            f"{ref.target} is an alias of {canonical}; reference `{canonical}`",
            f"Run `{FIX_COMMAND}` to replace it with {canonical}",
            column=ref.column,
            fixable=True,
        )

    def _reference(self, index: DocumentIndex, document: Document, ref: Reference, historical: bool, add: Add) -> None:
        if not is_id(ref.target):
            add(
                document,
                ref.line,
                f"{ref.field} must contain a full document ID, got {ref.target!r}",
                "Replace the value with the target document's ID",
                column=ref.column,
            )
            return
        if ref.field == "depends_on" and is_unit_anchor(document):
            problem = target_problem(index, ref.target)
            if problem is not None:
                replacement = handed_off(index, ref.target)
                if replacement and target_problem(index, replacement) is None:
                    if historical:
                        return
                    add(
                        document,
                        ref.line,
                        f"{ref.target} was handed off; reference `{replacement}`",
                        f"Run `{FIX_COMMAND}` to replace it with {replacement}",
                        fixable=True,
                    )
                else:
                    add(document, ref.line, problem, "Use one exact proposal/spec anchor ID")
            else:
                self._alias(index, document, ref, historical, add)
            return
        prefix = relation_prefixes().get(ref.field)
        if prefix and not ref.target.startswith(prefix):
            add(
                document,
                ref.line,
                f"{ref.field} takes {prefix} IDs, got {ref.target}",
                "Use an ID of the document kind the field takes",
                column=ref.column,
            )
            return
        fragment_key = ref.entry if ref.entry is not None else ref.rule
        if ref.bracket and not historical:
            written = _written(ref.target, fragment_key)
            add(
                document,
                ref.line,
                f"prose reference {written} must be written `{written}`, not [{written}]",
                f"Run `{FIX_COMMAND}` to convert it to backticks",
                column=ref.column,
                fixable=True,
            )
        problem = _resolve_problem(index, ref.target)
        if problem is None:
            self._alias(index, document, ref, historical, add)
            fragment = None if historical else _fragment_problem(index, ref.target, fragment_key)
            if fragment is not None:
                add(document, ref.line, fragment[0], fragment[1], column=ref.column)
            return
        if (
            historical
            and ref.target.startswith("FB-")
            and not index.by_id.get(ref.target)
            and not index.by_alias.get(ref.target)
        ):
            return
        spec = handed_off(index, ref.target)
        if spec is not None:
            if historical:
                return
            add(
                document,
                ref.line,
                f"{ref.target} was handed off; reference `{spec}`",
                f"Run `{FIX_COMMAND}` to replace it with {spec}",
                column=ref.column,
                fixable=True,
            )
            return
        add(document, ref.line, problem, "Create the intended document or correct the exact ID", column=ref.column)

    def _links(self, ctx: RuleContext, index: DocumentIndex, document: Document, add: Add) -> None:
        by_path = {d.path: d for d in index.documents}
        lines = ctx.cache.read_text(document.path).split("\n")
        base = document.path.rsplit("/", 1)[0]
        for link in ctx.cache.get_links(document.path):
            line_text = lines[link.line - 1] if 0 < link.line <= len(lines) else ""
            target = link.target
            if link.start > 0 and line_text[link.start - 1 : link.start] == "!":
                continue
            if any(char in target for char in "#?:") or target.startswith("/"):
                continue
            resolved = _normalize(f"{base}/{target}")
            destination = by_path.get(resolved) if resolved else None
            if destination is not None and (document.kind is Kind.MILESTONE or destination.kind is not Kind.MILESTONE):
                add(
                    document,
                    link.line,
                    f"internal document link {target} must be the ID `{destination.id}`",
                    f"Replace the Markdown link with `{destination.id}`",
                    column=link.start + 1,
                )

    def _glossary(self, ctx: RuleContext, index: DocumentIndex) -> tuple[list[Violation], set[tuple[str, int, str]]]:
        found: list[Violation] = []
        examined: set[tuple[str, int, str]] = set()
        for directory in _steering_directories(ctx):
            findings, seen = self._glossary_file(ctx, index, f"{directory}/glossary.md")
            found.extend(findings)
            examined.update(seen)
        return found, examined

    def _glossary_file(
        self, ctx: RuleContext, index: DocumentIndex, path: str
    ) -> tuple[list[Violation], set[tuple[str, int, str]]]:
        """Resolve Owner cells of one ID-free canonical glossary without duplicating steering citations."""
        if not ctx.is_file_targeted(path):
            return [], set()
        # find_files honors snapshot contents, exclusions and symlink policy; never read the live tree directly.
        if ctx.workspace_root / path not in ctx.cache.find_files(
            ctx.workspace_root / path.rsplit("/", 1)[0], extensions=(".md",)
        ):
            return [], set()
        text = ctx.cache.read_text_strict(path)
        if text is None:
            return [], set()
        found: list[Violation] = []
        examined: set[tuple[str, int, str]] = set()
        for number, _, target in _owners(text):
            examined.add((path, number, target))
            problem = _resolve_problem(index, target)
            alias = problem is None and index.canonical_id(target) != target
            if alias:
                problem = (
                    f"Owner {target} is an alias of {index.canonical_id(target)}; name `{index.canonical_id(target)}`"
                )
            if problem:
                found.append(
                    Violation(
                        rule_id=self.id,
                        file=path,
                        line=number,
                        message=problem,
                        remediation=f"Run `{FIX_COMMAND}` to replace the alias"
                        if alias
                        else "Correct the glossary Owner ID or give its intended document a unique ID",
                        fixable=alias,
                    )
                )
        return found, examined

    def _steering(self, ctx: RuleContext, index: DocumentIndex, examined: set[tuple[str, int, str]]) -> list[Violation]:
        """Resolve the backtick-quoted IDs of the ID-free steering files; aliases are fixable without graph edges."""
        found: list[Violation] = []
        for path in _steering_files(ctx):
            if not ctx.is_file_targeted(path):
                continue
            text = ctx.cache.read_text_strict(path)
            if text is None:
                continue
            for number, column, target, rule in _citations(text):
                if rule is None and (path, number, target) in examined:
                    continue
                problem = _resolve_problem(index, target)
                alias = problem is None and index.canonical_id(target) != target
                if alias:
                    problem = (
                        f"{target} is an alias of {index.canonical_id(target)}; name `{index.canonical_id(target)}`"
                    )
                fragment = _fragment_problem(index, target, rule) if problem is None else None
                if fragment is not None:
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=path,
                            line=number,
                            column=column + 1,
                            message=fragment[0],
                            remediation=fragment[1],
                        )
                    )
                if problem:
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=path,
                            line=number,
                            column=column + 1,
                            message=problem,
                            remediation=f"Run `{FIX_COMMAND}` to replace the alias"
                            if alias
                            else "Correct the cited ID or give its intended document a unique ID",
                            fixable=alias,
                        )
                    )
        return found

    def _quick_references(self, ctx: RuleContext, index: DocumentIndex, *, targeted: bool = True) -> list[str]:
        """The targeted quick references: Markdown files matching ``quick_references`` that are neither indexed
        documents (checked as documents) nor steering files (checked by ``_steering``)."""
        indexed = {document.path for document in index.documents}
        steering = _steering_directories(ctx)
        paths: list[str] = []
        for file in ctx.cache.find_files(ctx.workspace_root, extensions=(".md",)):
            path = ctx.relative_path(file)
            if (
                path is None
                or grouped_path(path) != path
                or path in indexed
                or _is_steering(path, steering)
                or (is_material_path(path) and path not in LOCAL_NOTES)
                or (targeted and not ctx.is_file_targeted(path))
            ):
                continue
            settings: DocumentReferenceSettings = ctx.settings(self, path)
            if any(match_path(pattern, path) for pattern in settings.quick_references) and (
                ctx.has_targets or not index.is_historical_path(path)
            ):
                paths.append(path)
        return paths

    def _quick(self, ctx: RuleContext, index: DocumentIndex, paths: list[str]) -> list[Violation]:
        """Resolve the backtick-quoted IDs of the quick references; an alias is fixable, without graph edges."""
        found: list[Violation] = []
        for path in paths:
            text = ctx.cache.read_text_strict(path)
            if text is None:
                continue
            for number, column, target, rule in _citations(text):
                problem = _resolve_problem(index, target)
                canonical = index.canonical_id(target) if problem is None else None
                fragment = _fragment_problem(index, target, rule) if problem is None else None
                if fragment is not None:
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=path,
                            line=number,
                            column=column + 1,
                            message=fragment[0],
                            remediation=fragment[1],
                        )
                    )
                if canonical is not None and canonical != target:
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=path,
                            line=number,
                            column=column + 1,
                            message=f"{target} is an alias of {canonical}; reference `{canonical}`",
                            remediation=f"Run `{FIX_COMMAND}` to replace it with {canonical}",
                            fixable=True,
                        )
                    )
                elif problem:
                    found.append(
                        Violation(
                            rule_id=self.id,
                            file=path,
                            line=number,
                            column=column + 1,
                            message=problem,
                            remediation="Correct the cited ID or give its intended document a unique ID",
                        )
                    )
        return found

    def fix(self, ctx: RuleContext) -> list[str]:
        require_layout(ctx)
        index = document_index(ctx)
        invalid = workspace_problems(ctx)
        changed: list[str] = []
        for document in index.documents:
            if (
                document.path in invalid
                or index.is_historical(document)
                or not ctx.is_file_targeted(document.path)
                or is_reserved_knowledge_path(document.path)
            ):
                continue
            references = [
                ref
                for ref in document.references
                if ref.field != "proposals"
                and (document.kind is Kind.MILESTONE or not ref.target.startswith("MS-"))
                and (not is_material(document) or ref.field in _ROLE_FIELDS)
            ]
            mapping: dict[str, str] = {}
            for ref in references:
                spec = handed_off(index, ref.target)
                if spec is None:
                    spec = _alias_target(index, document, ref.target)
                if spec is not None:
                    if ref.field == "depends_on" and is_unit_anchor(document) and target_problem(index, spec):
                        continue
                    mapping[ref.target] = spec
                elif ref.bracket:
                    mapping.setdefault(ref.target, ref.target)
            if not mapping:
                continue
            text = ctx.cache.read_text_strict(document.path)
            if text is None:
                continue
            updated = rewrite(text, references, mapping)
            if updated != text:
                ctx.cache.write_text(document.path, updated, dry_run=ctx.dry_run)
                changed.append(document.path)
        steering = [path for path in _steering_files(ctx) if ctx.is_file_targeted(path)]
        for path in [*steering, *self._quick_references(ctx, index)]:
            if path in invalid or index.is_historical_path(path):
                continue
            text = ctx.cache.read_text_strict(path)
            if text is None:
                continue
            updated = _rewrite_citations(text, index)
            if path.rsplit("/", 1)[-1] == "glossary.md" and path in steering:
                updated = _rewrite_owners(updated, index)
            if updated != text:
                ctx.cache.write_text(path, updated, dry_run=ctx.dry_run)
                changed.append(path)
        return changed


def _owners(text: str) -> Iterator[tuple[int, int, str]]:
    """Line number, absolute ID offset and ID of references in recognized glossary Owner cells."""
    state, previous = "", 0
    for line in visible_lines(text):
        if line.number != previous + 1:
            state = ""
        previous = line.number
        # Masking can turn the first cell into whitespace; only original source identifies an outer pipe.
        original = text[line.offset : line.offset + len(line.text)]
        start = len(original) - len(original.lstrip())
        start += int(original.lstrip().startswith("|"))
        row = line.text[start:].rstrip().removesuffix("|")
        raw = row.split("|")
        cells = [cell.strip() for cell in raw]
        if cells == ["Term", "Definition", "Owner", "Avoid", "Code identifiers"]:
            state = "header"
            continue
        if state == "header":
            state = "rows" if len(cells) == 5 and all(re.fullmatch(r":?-{3,}:?", c) for c in cells) else ""
            continue
        if state != "rows" or "|" not in line.text:
            state = ""
            continue
        if len(raw) < 3:
            continue
        start += sum(len(cell) + 1 for cell in raw[:2])
        for match in re.finditer(rf"`({ID_SOURCE})`|\[({ID_SOURCE})\]", raw[2]):
            group = 1 if match.group(1) else 2
            if not match.group(group).startswith("MS-"):
                yield line.number, line.offset + start + match.start(group), match.group(group)


def _rewrite_owners(text: str, index: DocumentIndex) -> str:
    for _, start, target in reversed(list(_owners(text))):
        if (
            _resolve_problem(index, target) is None
            and (canonical := index.canonical_id(target)) != target
            and text[start : start + len(target)] == target
        ):
            text = text[:start] + canonical + text[start + len(target) :]
    return text


def _steering_directories(ctx: RuleContext) -> list[str]:
    """``docs/reference/background`` and the steering directory of every registered namespace."""
    return [f"{root}/reference/background" for root in docs_roots(namespaces(ctx))]


def _is_steering(path: str, directories: Sequence[str]) -> bool:
    """Whether ``path`` is a steering file: Markdown directly in one of ``directories``, other than ``README.md``."""
    return path.rsplit("/", 1)[0] in directories and path.endswith(".md") and not path.endswith("/README.md")


def _steering_files(ctx: RuleContext) -> Iterator[str]:
    """The steering files of the workspace, directory by directory, root first (in the cache's file order)."""
    directories = _steering_directories(ctx)
    for directory in directories:
        for file in ctx.cache.find_files(ctx.workspace_root / directory, extensions=(".md",)):
            path = ctx.relative_path(file)
            if path is not None and _is_steering(path, directories):
                yield path


def _cited(text: str) -> Iterator[Reference]:
    """ID-free sources use the same prose grammar but accept only code spans outside Owner cells."""
    for ref in body_references(text, path=""):
        if not ref.bracket and not ref.target.startswith("MS-"):
            yield ref


def _citations(text: str) -> Iterator[tuple[int, int, str, str | None]]:
    """Line, zero-based column of the opening backtick, ID and optional rule or entry fragment."""
    for ref in _cited(text):
        yield ref.line, ref.column - 2, ref.target, ref.entry if ref.entry is not None else ref.rule


def _rewrite_citations(text: str, index: DocumentIndex) -> str:
    """Replace only the parsed alias, leaving its fragment and delimiters in place."""
    refs = list(_cited(text))
    mapping = {ref.target: index.canonical_id(ref.target) for ref in refs}
    return rewrite(text, refs, {key: value for key, value in mapping.items() if key != value})


def _normalize(path: str) -> str | None:
    """``path`` with ``.`` and ``..`` segments resolved; ``None`` when it leaves the workspace."""
    parts: list[str] = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(part)
    return "/".join(parts)
