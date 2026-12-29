"""Select owner passages through positive adoption links only. Reverse consumers are output, never edges."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field, replace

from devkit_docs.base.errors import ChoicesIncompleteWarning
from devkit_docs.features.documents.models.choices import Declaration, Location, Passage, Reason, Source, Trail
from devkit_docs.features.documents.models.ids import is_rule_slug
from devkit_docs.features.documents.models.namespace import GLOBAL, Namespace
from devkit_docs.features.documents.models.parse import body_references
from devkit_docs.features.documents.models.supersession import replacement_texts, same_text, supersedes_ids
from devkit_docs.features.documents.models.traces import outcome_traces
from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.features.documents.services.choice_paths import Hit, Membership, coverage
from devkit_docs.features.documents.services.traces import resolve_target

type Subject = tuple[str, str]
type Entry = tuple[Source, Declaration]
type Identity = tuple[str, int]
type Route = frozenset[Identity]


@dataclass
class Adoption:
    """All positive links from one feature in one mode, including links outside a query."""

    consumer: str
    root: str
    mode: str
    fragments: dict[Identity, set[str]] = field(default_factory=lambda: defaultdict(set))
    entries: list[Entry] = field(default_factory=list)
    trails: dict[Identity, list[tuple[str, Trail]]] = field(default_factory=lambda: defaultdict(list))

    @property
    def applicability(self) -> str:
        return f"{self.root}/{self.mode}"

    def add(self, item: Source, block: Declaration, fragment: str, trail: Trail) -> None:
        key = item.path, block.line
        if key not in self.fragments:
            self.entries.append((item, block))
        self.fragments[key].add(fragment)
        self.trails[key].append((fragment, trail))


@dataclass(frozen=True)
class Choice:
    subject: str
    source_scope: str
    applicable_scope: str
    passage: Passage
    path: str
    basis: str = field(compare=False)  # Distinct routes can cite different lines of the same owner.
    reasons: set[Reason] = field(default_factory=set, compare=False)

    def key(self) -> tuple[str, str, str, str, int, int, str, int]:
        p = self.passage
        return self.subject, self.source_scope, self.applicable_scope, p.owner, p.start, p.end, p.text, p.extent.offset

    def fields(self, text: bool) -> dict[str, object]:
        p = self.passage
        return {
            "subject": self.subject,
            "source_scope": self.source_scope,
            "applicable_scope": self.applicable_scope,
            "owner": p.owner,
            "path": self.path,
            "start_line": p.start,
            "end_line": p.end,
            "basis": self.basis,
            "status": p.status,
            "source_link": f"{self.path}#L{p.start}-L{p.end}",
            **({"reasons": [reason.fields() for reason in sorted(self.reasons)]} if self.reasons else {}),
            **({"text": p.text} if text else {}),
        }


@dataclass(frozen=True, order=True)
class Consumer:
    subject: str
    source_scope: str
    applicable_scope: str
    owner: str


def _for_selection(item: Source) -> Source:
    """Only typed invariant resolution appends to the shared declarations and diagnostics."""
    if not item.invariant_targets:
        return item
    declarations = [
        replace(block, fields={**block.fields, "Applies": block.fields["Applies"].copy()}, links=block.links.copy())
        for block in item.declarations
    ]
    return replace(item, declarations=declarations, invariant_problems=item.invariant_problems.copy())


class ChoiceReader:
    def __init__(self, index: DocumentIndex, texts: dict[str, str], sources: list[Source]) -> None:
        self.index = index
        self.texts = texts
        sources = [_for_selection(item) for item in sources]
        self.visible = {item.path: item for item in sources}
        self.owners: dict[str, list[Source]] = defaultdict(list)
        self.subjects: dict[Subject, list[Entry]] = defaultdict(list)
        self.areas: dict[Subject, list[Entry]] = defaultdict(list)
        self.successors: dict[str, list[str]] = defaultdict(list)
        self.problems: dict[str, ChoicesIncompleteWarning] = {}
        self.rows: set[Choice] = set()
        self.mode: str | None = None
        self.reasons: dict[Choice, set[Reason]] = {}
        self.consumers: set[Consumer] = set()
        for source in sources:
            self.owners[source.name].append(source)
            for block in source.declarations:
                for subject in dict.fromkeys(block.fields.get("Subject", [])):
                    key = source.namespace, subject
                    self.subjects[key].append((source, block))
                    if "Owning area" in block.fields:
                        self.areas[key].append((source, block))
        for doc in index.documents:
            if doc.id.startswith("ADR-") and doc.path in texts and doc.status.lower() == "accepted":
                for earlier in supersedes_ids(doc.frontmatter.get("supersedes")):
                    self.successors[index.canonical_id(earlier)].append(doc.id)

        indexed_paths = {doc.path: doc for doc in index.documents}
        for source in sources:
            if not source.invariant_targets:
                continue
            typed = indexed_paths[source.path].frontmatter["invariants"]
            for position, target in enumerate(typed):
                if target not in source.invariant_targets:
                    continue
                try:
                    owner = self.resolve(target)
                except ValueError as exc:
                    source.invariant_problems.append((target, f"invariants: {exc}"))
                    continue
                # A path-only owner is valid only if neither the path nor the ID claims another document.
                declared = index.canonical(target)
                if (declared and declared[0].path != owner.path) or (not declared and owner.path in indexed_paths):
                    source.invariant_problems.append((target, f"invariants: {target} conflicts with {owner.path}"))
                    continue
                for block in source.declarations:
                    block.fields["Applies"].append(target)
                    block.links.append(("invariants", position, target))

    def warn(self, where: str, reason: str) -> None:
        message = f"{where}: {reason}"
        self.problems[message] = ChoicesIncompleteWarning(message, target_files=[where])

    def resolve(self, name: str) -> Source:
        found = self.owners.get(self.index.canonical_id(name), [])
        declared = self.index.declares(name)
        if len(found) != 1 or (declared and self.index.canonical(name) is None):
            paths = ", ".join(sorted({item.path for item in found} | {doc.path for doc in declared}))
            raise ValueError(f"missing or duplicate owner {name} {paths}".strip())
        return found[0]

    def _evidence(self, written: str, passage: Passage) -> str:
        target = self.index.canonical(written)
        if target is None or self.index.is_browsing_historical(target[0]):
            raise ValueError(f"missing, superseded or ambiguous evidence {written}")
        doc = target[0]
        if not doc.id.startswith("ADR-"):
            return doc.path
        if doc.status.lower() != "accepted" or doc.path not in self.texts:
            raise ValueError(f"unaccepted decision {written}")
        text = self.texts[doc.path]
        lines = [
            trace.item_line
            for trace in outcome_traces(text)
            for trace_target in trace.targets
            if passage.owner in resolve_target(self.index, trace_target).rules
        ]
        links = [f"{doc.path}#L{line}" for line in lines] or [doc.path]
        partials = [item for item in replacement_texts(text) if item.pointer]
        for item in partials:
            if self.index.canonical_id(item.id) not in self.successors[doc.id]:
                raise ValueError(f"unresolved partial supersession by {item.id} at {doc.path}:{item.line}")
        for successor in self.successors[doc.id]:
            current = self.index.canonical(successor)
            if current is None:
                raise ValueError(f"ambiguous successor {successor} of {doc.id}")
            newer = current[0]
            statements = [
                item
                for item in replacement_texts(self.texts[newer.path])
                if not item.pointer and self.index.canonical_id(item.id) == doc.id
            ]
            pointers = [item for item in partials if self.index.canonical_id(item.id) == successor]
            if (
                len(statements) != 1
                or len(pointers) != 1
                or not statements[0].text
                or not same_text(statements[0].text, pointers[0].text)
                or passage.owner in statements[0].text
            ):
                raise ValueError(f"unresolved partial supersession of {doc.id} in {newer.path}")
            links.append(f"{newer.path}#L{statements[0].line}")
        return ", ".join(links)

    def _basis(self, source: Source, block: Declaration, passage: Passage, adoption: Adoption, route: Route) -> str:
        basis = block.one("Basis")
        links = [f"{source.path}#L{block.line}"]
        citations = []
        for citation in body_references(basis, path=source.path):
            if citation.rule is not None:
                cited = self.index.canonical(citation.target)
                if cited is None or len(self.index.rules_named(cited[0], citation.rule)) != 1:
                    raise ValueError(f"missing or ambiguous evidence {citation.target}#{citation.rule}")
            citations.append(citation.target)
        if basis.startswith("ADR-"):
            citations.append(basis.split()[0])
        links.extend(self._evidence(name, passage) for name in dict.fromkeys(citations))
        premises = block.fields.get("Premise", [])
        if basis.lower().startswith("derived") or premises or "Reasoning" in block.fields:
            if not premises or not block.one("Reasoning"):
                raise ValueError("unsupported inference, supply Premise and Reasoning")
            for premise in premises:
                name, _, fragment = premise.partition("#")
                owner = self.resolve(name)
                if " | " not in fragment or owner.namespace not in {GLOBAL, source.namespace}:
                    raise ValueError(f"provide an exact applicable premise for {name}")
                fact = owner.passage("#" + fragment)
                if fact.status == "planned" and passage.status != "planned":
                    raise ValueError(f"planned premise {name} cannot establish current choices")
                for origin, location in owner.premise_claims(fact.extent, adoption.mode):
                    try:
                        self._choice(owner, origin, location, adoption, route)
                    except ValueError as exc:
                        raise ValueError(f"invalid premise at {owner.path}:{origin.line}: {exc}") from exc
                links.append(f"{premise} ({owner.path}#L{fact.start})")
            links.append(block.one("Reasoning"))
        if "Refines" in block.fields:
            links.extend([block.one("Refines"), block.one("Within")])
        return " / ".join([basis, *links])

    def _choice(
        self, source: Source, block: Declaration, location: Location, adoption: Adoption, route: Route = frozenset()
    ) -> tuple[Choice, Choice | None]:
        """Validate one passage, whether displayed, cited as a premise or required as a parent."""
        identity = source.path, block.line
        if identity in route:
            raise ValueError(f"cyclic premise for {source.name}{location.fragment}")
        self.resolve(source.name)
        if block.choice_problem:
            raise ValueError(block.choice_problem)
        passage = source.validate(location)
        self._check_declaration(source, block, passage)
        path = route | {identity}
        parent = None
        proofs: set[Reason] = set()
        if "Refines" in block.fields:
            target = block.one("Refines")
            if not block.one("Within"):
                raise ValueError(f"missing discretion (Within) for {target}")
            matches, ambiguous = self._parents(source, block, adoption)
            if not matches:
                raise ValueError(f"{adoption.consumer} has no adoption of {target} in {adoption.applicability}")
            if ambiguous:
                raise ValueError(f"ambiguous refinement target {target} in {adoption.applicability}")
            for owner, origin, candidate in matches:
                parent, _ = self._choice(owner, origin, candidate, adoption, path)
                if parent.passage.status == "planned" and passage.status != "planned":
                    raise ValueError(f"current refinement of planned {target}")
                proofs.update(parent.reasons)
            if parent:
                parent.reasons.update(proofs)
            if self.mode and passage.status != "planned":
                proofs = {proof for proof in proofs if proof.status != "planned"}
                if not proofs:
                    raise ValueError(
                        f"{adoption.consumer} needs a current adoption of {target} in {adoption.applicability}"
                    )
        basis = self._basis(source, block, passage, adoption, path)
        row = Choice(block.one("Subject"), source.namespace, adoption.applicability, passage, source.path, basis)
        if self.mode:
            step = (source.name, source.path, "declaration", block.line)
            for fragment, trail in adoption.trails.get(identity, []):
                if not fragment or location.fragment == "#" + fragment or passage.owner == f"{source.name}#{fragment}":
                    kind = "adoption" if trail else "selector"
                    planned = any(self.visible[path].status == "planned" for _, path, _, _ in trail)
                    status = "planned" if planned else passage.status
                    row.reasons.add(Reason(kind, source.path, block.line, (*trail, step), basis=basis, status=status))
            for proof in proofs:
                row.reasons.add(
                    Reason(
                        "refinement", source.path, block.line, (*proof.route, step), basis=basis, status=passage.status
                    )
                )
        return row, parent

    def _check_declaration(self, source: Source, block: Declaration, passage: Passage) -> None:
        declarations = [
            entry
            for entry, location in source.claims()
            if entry.one("Subject") == block.one("Subject")
            and not location.problem
            and location.candidates == (passage.extent,)
        ]
        if sum(entry.scope == block.scope for entry in declarations) != 1:
            raise ValueError(f"duplicate declaration for {passage.owner} in {block.scope}")
        if any(
            entry.scope != block.scope
            and self._compatible(entry)
            and "all" in {entry.scope, block.scope}
            and any(
                entry.fields.get(key) != block.fields.get(key)
                for key in ("Basis", "Premise", "Reasoning", "Refines", "Within")
            )
            for entry in declarations
        ):
            self.warn(f"{source.path}:{block.line}", f"conflicting overlapping bases for {passage.owner}")

    def _check_subject(self, key: Subject) -> None:
        records = self.subjects[key]
        if not records:
            return
        if len(self.areas[key]) != 1:
            for item, block in self.areas[key] or records[:1]:
                self.warn(f"{item.path}:{block.line}", f"missing or duplicate Owning area for {key[1]}")
        for item, block in records:
            if not self._compatible(block):
                continue
            if item.namespace == GLOBAL and "Refines" in block.fields:
                self.warn(f"{item.path}:{block.line}", "only a package choice may refine a project choice")
            if block.problem:
                self.warn(f"{item.path}:{block.line}", block.problem)

    def _compatible(self, block: Declaration) -> bool:
        # Malformed scopes need a diagnostic before exclusion.
        return not self.mode or block.scope in {"all", self.mode} or not is_rule_slug(block.scope)

    @staticmethod
    def _matches(item: Source, locator: str, fragment: str) -> bool:
        """Accept the declared fragment and the canonical rule returned for the same clause."""
        if not fragment or locator.partition(" | ")[0] == "#" + fragment:
            return True
        try:
            return item.passage(locator).owner == f"{item.name}#{fragment}"
        except ValueError:
            return False  # Diagnose a broken locator only when its declaration is selected.

    def _candidates(self, item: Source, fragment: str) -> list[Declaration]:
        return [
            block
            for block in item.declarations
            if not fragment or any(self._matches(item, c, fragment) for c in block.fields.get("Choice", []))
        ]

    def _declared_owners(self, name: str) -> list[Source]:
        """Visible candidates for diagnostics, including conflicts. Declared IDs take precedence."""
        declared = self.index.by_id.get(name) or self.index.declares(name)
        if declared:
            return [self.visible[doc.path] for doc in declared if doc.path in self.visible]
        return self.owners.get(name, [])  # Direction records need no index entry.

    def _reaches(self, targets: list[str], mode: str, seeds: set[Subject]) -> bool:
        """Trace visible declarations for diagnostics only. Only _links can grant adoption."""
        pending = list(targets)
        seen = set()
        while pending:
            target = pending.pop()
            if not target or target in seen:
                continue
            seen.add(target)
            name, marker, fragment = target.partition("#")
            entries: list[Entry] = []
            if name.count("/") == 1:
                root, subject = name.split("/")
                if (root, subject) in seeds:
                    return True
                entries = [
                    (item, block) for item, block in self.subjects.get((root, subject), []) if block.scope == "all"
                ]
            else:
                owners = self._declared_owners(name)
                for item in owners:
                    candidates = self._candidates(item, fragment)
                    # A wrong mode can still identify a broken target.
                    compatible = [b for b in candidates if b.scope in {"all", mode}] if is_rule_slug(mode) else []
                    entries.extend((item, b) for b in compatible or candidates)
                if marker and (not fragment or not entries):
                    # Do not guess a subject for a broken fragment on a multi-subject owner.
                    for item in owners:
                        subjects = {v for b in item.declarations for v in b.fields.get("Subject", [])}
                        if len(subjects) == 1 and (item.namespace, next(iter(subjects))) in seeds:
                            return True
                    continue
            for item, block in entries:
                if any((item.namespace, value) in seeds for value in block.fields.get("Subject", [])):
                    return True
                if not fragment:
                    for key in ("Applies", "Refines"):
                        pending.extend(block.fields.get(key, []))
        return False

    def _links(
        self,
        source: Source,
        target: str,
        mode: str,
        seeds: set[Subject] | None,
    ) -> list[tuple[Source, Declaration, str]]:
        name, marker, fragment = target.partition("#")
        if marker and not fragment:
            raise ValueError(f"missing fragment on {target}")
        if name.count("/") == 1 and not fragment:
            namespace, subject = name.split("/")
            key = namespace, subject
            if namespace not in {GLOBAL, source.namespace} or key not in self.subjects:
                raise ValueError(f"missing or out-of-scope subject {name}")
            if seeds is None or key in seeds:
                self._check_subject(key)
            shared = [(item, block, "") for item, block in self.subjects[key] if block.scope == "all"]
            if not shared:
                raise ValueError(f"no shared choice for {target}, use an exact scoped relation")
            return shared
        item = self.resolve(name)
        if item.namespace not in {GLOBAL, source.namespace}:
            raise ValueError(f"out-of-scope owner {target}")
        matches = [
            (item, block, fragment) for block in self._candidates(item, fragment) if block.scope in {"all", mode}
        ]
        if not matches and not fragment and item.name.startswith("INV-") and not item.declarations:
            return []  # An invariant document that declares no choice is followed for its rules alone.
        if not matches:
            raise ValueError(f"missing or incompatible adoption {target} in {mode}")
        if (
            fragment
            and len(
                {
                    item.passage(locator)
                    for _, block, _ in matches
                    for locator in block.fields.get("Choice", [])
                    if self._matches(item, locator, fragment)
                }
            )
            != 1
        ):
            raise ValueError(f"ambiguous clause adoption {target}")
        return matches

    def _walk(
        self,
        item: Source,
        block: Declaration,
        adoption: Adoption,
        fragment: str,
        route: Route,
        seeds: set[Subject] | None,
        trail: Trail = (),
    ) -> None:
        where = f"{item.path}:{block.line}"
        identity = item.path, block.line
        local = any((item.namespace, value) in (seeds or ()) for value in block.fields.get("Subject", []))
        relevant = seeds is None or local
        try:
            self.resolve(item.name)
        except ValueError as exc:
            identity_problem = str(exc)
        else:
            identity_problem = ""
        if seeds and not local and (identity in route or block.problem or identity_problem):
            targets = block.fields.get("Refines", []) + ([] if fragment else block.fields.get("Applies", []))
            relevant = self._reaches(targets, adoption.mode, seeds)
        if identity in route:
            if relevant:
                self.warn(where, "cyclic adoption")
            return
        if block.problem:
            if relevant:
                self.warn(where, block.problem)
            # The scope governs every edge. Other malformed fields leave independent links usable.
            if not is_rule_slug(block.scope):
                return
        if identity_problem:
            if relevant:
                self.warn(where, identity_problem)
            return
        adoption.add(item, block, fragment, trail)
        if fragment:
            return
        for invalid, reason in item.invariant_problems:
            if seeds is None or local or self._reaches([invalid], adoption.mode, seeds):
                self.warn(item.path, reason)
        seen: set[str] = set()
        for field_name, position, target in block.links:
            if not self.mode and target in seen:
                continue
            seen.add(target)
            if not target:
                continue  # Already reported at its declaration.
            try:
                links = self._links(item, target, adoption.mode, seeds)
            except ValueError as exc:
                if local or seeds is None or self._reaches([target], adoption.mode, seeds):
                    self.warn(where, str(exc))
                continue
            step = (item.name, item.path, field_name, position)
            for other, declaration, slug in links:
                self._walk(other, declaration, adoption, slug, route | {identity}, seeds, (*trail, step))

    def _parents(
        self, item: Source, block: Declaration, adoption: Adoption
    ) -> tuple[list[tuple[Source, Declaration, Location]], bool]:
        """Match the exact physical claim, keeping ambiguity distinct from a disjoint adoption."""
        name, _, fragment = block.one("Refines").partition("#")
        if not fragment or item.namespace == GLOBAL or item.namespace != adoption.root:
            return [], False
        try:
            owner = self.resolve(name)
        except ValueError:
            return [], False
        if owner.namespace != GLOBAL or block.scope not in {"all", adoption.mode}:
            return [], False
        candidates = set()
        matches = []
        invalid = False
        for origin, location in owner.claims():
            if origin.scope not in {"all", adoption.mode} or origin.one("Subject") != block.one("Subject"):
                continue
            try:
                passage = owner.validate(location)
            except ValueError:
                if location.fragment == "#" + fragment:
                    invalid = True
                    candidates.update(location.candidates)
                continue
            if location.fragment != "#" + fragment and passage.owner != f"{owner.name}#{fragment}":
                continue
            candidates.add(passage.extent)
            fragments = adoption.fragments.get((owner.path, origin.line), set())
            if any(not f or location.fragment == "#" + f or passage.owner == f"{owner.name}#{f}" for f in fragments):
                matches.append((owner, origin, location))
        return matches, invalid or len(candidates) != 1

    def _display(self, row: Choice, consumer: str) -> None:
        self._check_subject((row.source_scope, row.subject))
        if self.mode:
            self.reasons.setdefault(row, row.reasons).update(row.reasons)
        self.rows.add(row)
        if consumer:
            self.consumers.add(Consumer(row.subject, row.source_scope, row.applicable_scope, consumer))

    def _project(self, adoption: Adoption, seeds: set[Subject] | None, checked: set[Identity]) -> None:
        """Choose rows only after every declaration of this feature and mode has contributed its edges."""
        for item, block in adoption.entries:
            key = item.namespace, block.one("Subject")
            if seeds is not None and key not in seeds:
                continue
            if key[1]:
                self._check_subject(key)
            if "Refines" in block.fields:
                continue
            fragments = adoption.fragments[item.path, block.line]
            for locator in block.fields.get("Choice", []):
                if not any(self._matches(item, locator, fragment) for fragment in fragments):
                    continue
                try:
                    row, _ = self._choice(item, block, item.locate(locator), adoption)
                    self._display(row, adoption.consumer)
                except ValueError as exc:
                    self.warn(f"{item.path}:{block.line}", str(exc))

        for (root, subject), records in self.subjects.items():
            if root != adoption.root or root == GLOBAL:
                continue
            local = seeds is None or (root, subject) in seeds
            if not local and (GLOBAL, subject) not in (seeds or ()):
                continue
            for item, block in records:
                if "Refines" not in block.fields:
                    continue
                identity = item.path, block.line
                reached = adoption.fragments.get(identity, set())
                parents, _ = self._parents(item, block, adoption)
                if not (local and reached) and not parents:
                    continue
                checked.add(identity)
                self._check_subject((root, subject))
                where = f"{item.path}:{block.line}"
                for locator in block.fields.get("Choice", []):
                    try:
                        row, parent = self._choice(item, block, item.locate(locator), adoption)
                        explicit = any(self._matches(item, locator, fragment) for fragment in reached)
                        self._display(row, adoption.consumer if explicit else "")
                        if parent:
                            self._display(parent, adoption.consumer)
                    except ValueError as exc:
                        self.warn(where, str(exc))

    def _adoptions(self, item: Source, seeds: set[Subject] | None) -> Iterator[Adoption]:
        adoptions: dict[str, Adoption] = {}
        for block in item.declarations:
            if not self._compatible(block):
                continue
            mode = self.mode or block.scope
            adoption = adoptions.setdefault(mode, Adoption(item.name, item.namespace, mode))
            self._walk(item, block, adoption, "", frozenset(), seeds)
        yield from adoptions.values()

    def _paths(
        self,
        paths: tuple[str, ...],
        mode: str,
        namespace: str | None,
        namespaces: Sequence[Namespace],
        adoptions: list[Adoption],
        owner: str | None,
    ) -> None:
        membership = Membership(self.index, namespaces)
        files = {}
        for path in sorted(set(paths)):
            root = membership.root(path)
            if namespace is not None and root not in {GLOBAL, namespace}:
                self.warn(path, f"package outside the selection, request --namespace {root}")
                root = GLOBAL
            files[path] = root

        # A path is never an edge. Only collect qualifying feature evidence for local refinements.
        candidates = []
        subjects: dict[str, set[Subject]] = defaultdict(set)
        for item in self.visible.values():
            if not item.name.startswith(f"{item.namespace}/intent/"):
                continue
            if item.namespace != GLOBAL and item.namespace not in files.values():
                continue
            if item.declarations and not any(self._compatible(block) for block in item.declarations):
                continue
            hits = coverage(self.texts[item.path], item.path, item.namespace, files, self.warn)
            if not hits:
                continue
            if not item.declarations:
                self.warn(item.path, "missing choice declaration for paths")
            for block in item.declarations:
                if not self._compatible(block):
                    continue
                where = f"{item.path}:{block.line}"
                if block.problem:
                    self.warn(where, block.problem)
                if "Choice" not in block.fields:
                    self.warn(where, "missing Choice for paths")
                    continue
                if "Refines" in block.fields:
                    subjects[item.namespace].add((GLOBAL, block.one("Subject")))
                candidates.append((item, block, hits))
        if not owner and subjects:
            for feature in self.visible.values():
                if feature.feature and feature.namespace in subjects:
                    adoptions.extend(self._adoptions(feature, subjects[feature.namespace]))
        for item, block, hits in candidates:
            by_root: dict[str, list[Hit]] = defaultdict(list)
            for hit in hits:
                by_root[hit.root].append(hit)
            for root, matches in by_root.items():
                if "Refines" not in block.fields:
                    self._path_choice(item, block, matches, Adoption("", root, mode))
                    continue
                found = False
                for adoption in adoptions:
                    parents, _ = self._parents(item, block, adoption)
                    if not parents:
                        continue
                    found = True
                    # The adopted project passage survives an invalid local refinement.
                    for source, origin, location in parents:
                        try:
                            parent, _ = self._choice(source, origin, location, adoption)
                            self._display(parent, adoption.consumer)
                        except ValueError as exc:
                            self.warn(f"{source.path}:{origin.line}", str(exc))
                    self._path_choice(item, block, matches, adoption)
                if not found:
                    self.warn(
                        f"{item.path}:{block.line}",
                        f"{owner or root} has no adoption of {block.one('Refines')} in {root}/{mode}",
                    )

    def _path_choice(
        self,
        item: Source,
        block: Declaration,
        hits: list[Hit],
        adoption: Adoption,
    ) -> None:
        where = f"{item.path}:{block.line}"
        step = (item.name, item.path, "declaration", block.line)
        for locator in block.fields["Choice"]:
            try:
                row, parent = self._choice(item, block, item.locate(locator), adoption)
            except ValueError as exc:
                self.warn(where, str(exc))
                continue
            trails = [reason.route for reason in row.reasons if reason.kind == "refinement"] if parent else [(step,)]
            for hit in hits:
                for trail in trails:
                    row.reasons.add(
                        Reason(
                            "path", item.path, hit.index, trail, hit.pattern, hit.file, row.basis, row.passage.status
                        )
                    )
            self._display(row, "")

    def select(
        self,
        owner: str | None,
        subject: str | None,
        area: str | None,
        namespace: str | None,
        *,
        mode: str | None = None,
        paths: tuple[str, ...] = (),
        namespaces: Sequence[Namespace] = (),
    ) -> None:
        self.mode = mode
        target = None
        if owner:
            try:
                target = self.resolve(owner)
            except ValueError as exc:
                self.warn(owner, str(exc))
                if paths and mode:
                    self._paths(paths, mode, namespace, namespaces, [], owner)
                return
        if paths and mode:
            adoptions = list(self._adoptions(target, None)) if target else []
            for adoption in adoptions:
                self._project(adoption, None, set())
            self._paths(paths, mode, namespace, namespaces, adoptions, owner)
            return
        seeds: set[Subject] = set()
        if target and not target.feature:
            seeds = {
                (target.namespace, subject)
                for block in target.declarations
                for subject in block.fields.get("Subject", [])
            }
            seeds.update((GLOBAL, block.one("Subject")) for block in target.declarations if "Refines" in block.fields)
        elif subject:
            seeds = {(item.namespace, subject) for records in self.owners.values() for item in records}
            seeds.add((GLOBAL, subject))
        elif area:
            seeds = {
                key
                for key, entries in self.areas.items()
                if area != "none" and any(b.one("Owning area") == area for _, b in entries)
            }
        package_only = not (owner or subject or area) and namespace not in {None, GLOBAL}
        checked: set[Identity] = set()
        for records in self.owners.values():
            for item in records:
                if not item.feature:
                    # A directly selected direction record can lack a usable subject entirely.
                    direct = item is target or (
                        not (owner or area or subject) and (not package_only or item.namespace == namespace)
                    )
                    for block in item.declarations:
                        if not self._compatible(block) or not block.problem:
                            continue
                        targets = block.fields.get("Refines", []) + block.fields.get("Applies", [])
                        if direct or (seeds and self._reaches(targets, block.scope, seeds)):
                            self.warn(f"{item.path}:{block.line}", block.problem)
                    continue
                if target and target.feature and target is not item:
                    continue
                if target and not target.feature and target.namespace != GLOBAL and item.namespace != target.namespace:
                    continue
                if package_only and item.namespace != namespace:
                    continue
                direct = (not subject and not area and (not target or target.feature)) or (area and item.area == area)
                if not direct and not seeds:
                    continue
                for adoption in self._adoptions(item, None if direct else seeds):
                    self._project(adoption, None if direct else seeds, checked)

        # A narrow owner remains discoverable even if nobody has adopted it yet.
        # A shared passage already expanded per mode must not acquire an extra "all" row.
        if not (target and target.feature):
            for key, records in self.subjects.items():
                if target and target.namespace != GLOBAL and key[0] != target.namespace:
                    continue
                if package_only and key[0] != namespace:
                    continue
                if (subject or area or owner) and key not in seeds:
                    continue
                self._check_subject(key)
                for item, block in records:
                    if not self._compatible(block):
                        continue
                    if "Refines" in block.fields:
                        if (item.path, block.line) not in checked:
                            self.warn(
                                f"{item.path}:{block.line}",
                                f"incompatible local scope or missing adoption for {block.one('Refines')} in {item.namespace}/{block.scope}",
                            )
                        continue
                    if item.feature:
                        continue
                    for locator in block.fields.get("Choice", []):
                        try:
                            passage = item.passage(locator)
                            if not mode and any(
                                r.subject == key[1]
                                and r.passage == passage
                                and (block.scope == "all" or r.applicable_scope == f"{item.namespace}/{block.scope}")
                                for r in self.rows
                            ):
                                continue
                            standalone = Adoption("", item.namespace, mode or block.scope)
                            standalone.add(item, block, "", ())
                            row, _ = self._choice(item, block, item.locate(locator), standalone)
                            self._display(row, "")
                        except ValueError as exc:
                            self.warn(f"{item.path}:{block.line}", str(exc))
