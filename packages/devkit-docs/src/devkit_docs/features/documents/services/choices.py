"""Select owner passages through positive adoption links only. Reverse consumers are output, never edges."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from devkit_docs.base.errors import ChoicesIncompleteWarning
from devkit_docs.features.documents.models.choices import Declaration, Passage, Source
from devkit_docs.features.documents.models.ids import is_rule_slug
from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.models.parse import body_references
from devkit_docs.features.documents.models.supersession import replacement_texts, same_text, supersedes_ids
from devkit_docs.features.documents.models.traces import outcome_traces
from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.features.documents.services.traces import resolve_target

type Subject = tuple[str, str]
type Entry = tuple[Source, Declaration]
type Adoptions = dict[str, set[tuple[str, str]]]  # Applicability -> (originating feature, selected fragment)


@dataclass(frozen=True)
class Choice:
    subject: str
    source_scope: str
    applicable_scope: str
    passage: Passage
    path: str
    basis: str = field(compare=False)  # Distinct routes can cite different lines of the same owner.

    def key(self) -> tuple[str, str, str, str, int, int, str]:
        p = self.passage
        return self.subject, self.source_scope, self.applicable_scope, p.owner, p.start, p.end, p.text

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
            **({"text": p.text} if text else {}),
        }


@dataclass(frozen=True, order=True)
class Consumer:
    subject: str
    source_scope: str
    applicable_scope: str
    owner: str


class ChoiceReader:
    def __init__(self, index: DocumentIndex, texts: dict[str, str], sources: list[Source]) -> None:
        self.index = index
        self.texts = texts
        self.owners: dict[str, list[Source]] = defaultdict(list)
        self.subjects: dict[Subject, list[Entry]] = defaultdict(list)
        self.areas: dict[Subject, list[Entry]] = defaultdict(list)
        self.successors: dict[str, list[str]] = defaultdict(list)
        self.problems: dict[str, ChoicesIncompleteWarning] = {}
        self.reached: dict[tuple[str, int], Adoptions] = defaultdict(lambda: defaultdict(set))
        self.adopters: dict[Choice, set[str]] = defaultdict(set)
        self.rows: set[Choice] = set()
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

    def _basis(
        self, source: Source, block: Declaration, passage: Passage, route: frozenset[tuple[str, int]] = frozenset()
    ) -> str:
        identity = source.path, block.line
        if identity in route:
            raise ValueError(f"cyclic premise for {passage.owner}")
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
                # A cited clause may itself be derived. Check that chain against the very same text.
                for origin, location in owner.claims():
                    if not any(fact.extent.overlaps(span) for span in location.candidates):
                        continue
                    try:
                        if origin.problem:
                            raise ValueError(origin.problem)
                        claimed = owner.validate(location)
                        self._check_declaration(owner, origin, claimed)
                        self._basis(owner, origin, claimed, route | {identity})
                    except ValueError as exc:
                        raise ValueError(f"invalid premise at {owner.path}:{origin.line}: {exc}") from exc
                links.append(f"{premise} ({owner.path}#L{fact.start})")
            links.append(block.one("Reasoning"))
        if "Refines" in block.fields:
            links.extend([block.one("Refines"), block.one("Within")])
        return " / ".join([basis, *links])

    def _choice(self, source: Source, block: Declaration, locator: str, applicability: str) -> Choice:
        passage = source.passage(locator)
        self._check_declaration(source, block, passage)
        basis = self._basis(source, block, passage)
        return Choice(block.one("Subject"), source.namespace, applicability, passage, source.path, basis)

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
            if item.namespace == GLOBAL and "Refines" in block.fields:
                self.warn(f"{item.path}:{block.line}", "only a package choice may refine a project choice")
            if block.problem:
                self.warn(f"{item.path}:{block.line}", block.problem)

    @staticmethod
    def _matches(item: Source, locator: str, fragment: str) -> bool:
        """Accept the declared fragment and the canonical rule returned for the same clause."""
        if not fragment or locator.partition(" | ")[0] == "#" + fragment:
            return True
        try:
            return item.passage(locator).owner == f"{item.name}#{fragment}"
        except ValueError:
            return False  # Diagnose a broken locator only when its declaration is selected.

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
            (item, block, fragment)
            for block in item.declarations
            if block.scope in {"all", mode}
            and (not fragment or any(self._matches(item, c, fragment) for c in block.fields.get("Choice", [])))
        ]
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
        mode: str,
        applicability: str,
        consumer: str,
        fragment: str,
        route: frozenset[tuple[str, int]],
        selected: set[Choice],
        seeds: set[Subject] | None,
    ) -> None:
        where = f"{item.path}:{block.line}"
        identity = item.path, block.line
        key = item.namespace, block.one("Subject")
        relevant = seeds is None or any((item.namespace, value) in seeds for value in block.fields.get("Subject", []))
        if identity in route:
            if relevant:
                self.warn(where, "cyclic adoption")
            return
        if block.problem:
            if relevant:
                self.warn(where, block.problem)
            # A broken local restriction cannot conceal a separately usable project adoption.
            if "Refines" not in block.fields or not is_rule_slug(block.scope):
                return
        try:
            self.resolve(item.name)
        except ValueError as exc:
            if relevant:
                self.warn(where, str(exc))
            return
        if relevant and "Refines" in block.fields:
            self.reached[identity][applicability].add((consumer, fragment))
            if "Choice" not in block.fields:
                self.warn(where, "missing local Choice for refinement")
        if relevant and key[1]:
            self._check_subject(key)
        # A refinement is admitted only after verifying its exact adopted project target.
        for locator in () if not relevant or "Refines" in block.fields else block.fields.get("Choice", []):
            if not self._matches(item, locator, fragment):
                continue
            try:
                selected.add(self._choice(item, block, locator, applicability))
            except ValueError as exc:
                self.warn(where, str(exc))
        if fragment:
            return
        for target in dict.fromkeys(block.fields.get("Applies", [])):
            try:
                links = self._links(item, target, mode, seeds)
            except ValueError as exc:
                name = self.index.canonical_id(target.partition("#")[0])
                if (
                    relevant
                    or tuple(name.split("/")) in (seeds or ())
                    or any(
                        (item.namespace, b.one("Subject")) in (seeds or ())
                        for item in self.owners.get(name, [])
                        for b in item.declarations
                    )
                ):
                    self.warn(where, str(exc))
                continue
            for other, declaration, slug in links:
                self._walk(other, declaration, mode, applicability, consumer, slug, route | {identity}, selected, seeds)

    def _parents(self, root: str, subject: str, block: Declaration) -> dict[str, Choice | None]:
        """Find relevant adoptions first. A non-unique target remains relevant but has no usable parent."""
        target = block.one("Refines")
        name, _, fragment = target.partition("#")
        if not fragment:
            return {}
        try:
            owner = self.resolve(name)
        except ValueError:
            return {}
        if owner.namespace != GLOBAL:
            return {}
        adopted: dict[str, list[Choice]] = defaultdict(list)
        for row in self.adopters:
            mode = row.applicable_scope.split("/", 1)[1]
            if (
                row.subject == subject
                and row.path == owner.path
                and row.applicable_scope.startswith(root + "/")
                and block.scope in {"all", mode}
            ):
                adopted[row.applicable_scope].append(row)
        parents = {}
        for applicability, rows in adopted.items():
            mode = applicability.split("/", 1)[1]
            candidates = set()
            invalid = False
            for declaration, location in owner.claims():
                if declaration.scope not in {"all", mode} or declaration.one("Subject") != subject:
                    continue
                try:
                    passage = owner.validate(location)
                except ValueError:
                    if location.fragment == "#" + fragment:
                        invalid = True
                        candidates.update(location.candidates)
                    continue
                if location.fragment == "#" + fragment or passage.owner == f"{owner.name}#{fragment}":
                    candidates.add(passage.extent)
            matches = [row for row in rows if row.passage.extent in candidates]
            if matches:
                parents[applicability] = matches[0] if len(candidates) == 1 and not invalid else None
        return parents

    def _refinements(self, namespace: str | None, *, full: bool, seeds: set[Subject]) -> None:
        """Add package refinements only to the exact project clause in its adopted mode."""
        for (root, subject), records in self.subjects.items():
            if root == GLOBAL or (namespace and namespace != root):
                continue
            requested = full or (root, subject) in seeds
            for item, block in records:
                if "Refines" not in block.fields:
                    continue
                where = f"{item.path}:{block.line}"
                target = block.one("Refines")
                reached = self.reached.get((item.path, block.line), {})
                adopted = self._parents(root, subject, block)
                if not requested and not reached and not adopted:
                    continue
                self._check_subject((root, subject))
                if "Choice" not in block.fields:
                    self.warn(where, "missing local Choice for refinement")
                    continue
                for applicability in sorted(reached.keys() | adopted.keys() or {f"{root}/{block.scope}"}):
                    parent = adopted.get(applicability)
                    if applicability in adopted and parent is None:
                        self.warn(where, f"ambiguous refinement target {target} in {applicability}")
                        continue
                    if block.problem or parent is None or not block.one("Within"):
                        self.warn(
                            where, f"incompatible local scope or missing discretion for {target} in {applicability}"
                        )
                        continue
                    eligible = []
                    for consumer, fragment in sorted(reached.get(applicability, ())):
                        if consumer in self.adopters[parent]:
                            eligible.append((consumer, fragment))
                        else:
                            self.warn(where, f"{consumer} has no adoption of {target} in {applicability}")
                    for locator in block.fields.get("Choice", []):
                        try:
                            self.resolve(item.name)
                            local = self._choice(item, block, locator, applicability)
                            if parent.passage.status == "planned" and local.passage.status != "planned":
                                raise ValueError(f"current refinement of planned {target}")
                            self.rows.add(local)
                            for consumer, fragment in eligible:
                                if self._matches(item, locator, fragment):
                                    self.consumers.add(Consumer(subject, root, applicability, consumer))
                        except ValueError as exc:
                            self.warn(where, str(exc))

    def select(
        self,
        owner: str | None,
        subject: str | None,
        area: str | None,
        namespace: str | None,
    ) -> None:
        target = None
        if owner:
            try:
                target = self.resolve(owner)
            except ValueError as exc:
                self.warn(owner, str(exc))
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
        for records in self.owners.values():
            for item in records:
                if not item.feature or (target and target.feature and target is not item):
                    continue
                if target and not target.feature and target.namespace != GLOBAL and item.namespace != target.namespace:
                    continue
                if package_only and item.namespace != namespace:
                    continue
                direct = (not subject and not area and (not target or target.feature)) or (area and item.area == area)
                if not direct and not seeds:
                    continue
                for block in item.declarations:
                    mode = block.scope
                    applicability = f"{item.namespace}/{mode}"
                    selected: set[Choice] = set()
                    self._walk(
                        item,
                        block,
                        mode,
                        applicability,
                        item.name,
                        "",
                        frozenset(),
                        selected,
                        None if direct else seeds,
                    )
                    for row in selected:
                        self.adopters[row].add(item.name)
                        self.rows.add(row)
                        self.consumers.add(Consumer(row.subject, row.source_scope, applicability, item.name))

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
                    if item.feature or "Refines" in block.fields:
                        continue
                    for locator in block.fields.get("Choice", []):
                        try:
                            self.resolve(item.name)
                            if block.problem:
                                raise ValueError(block.problem)
                            row = self._choice(item, block, locator, f"{item.namespace}/{block.scope}")
                            if block.scope != "all" or not any(r.passage == row.passage for r in self.rows):
                                self.rows.add(row)
                        except ValueError as exc:
                            self.warn(f"{item.path}:{block.line}", str(exc))
        self._refinements(namespace, full=not (owner or area or subject), seeds=seeds)
