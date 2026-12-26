"""Explicit choice declarations and exact owner-relative passage locators."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field

from devkit_docs.features.documents.models.ids import is_rule_slug, rule_slug
from devkit_docs.features.documents.models.markdown import body_start, visible_lines
from devkit_docs.features.documents.models.model import Rule

_FIELDS = {"Subject", "Owning area", "Choice", "Scope", "Applies", "Basis", "Refines", "Within", "Premise", "Reasoning"}
PURPOSE_HEADING = re.compile(r" {0,3}##\s+Purpose(?:\s+#+)?\s*")
_HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")


@dataclass(frozen=True)
class Extent:
    # Identity within a snapshot is physical. A heading and a rule may name the same text.
    path: str
    offset: int
    text: str
    start: int = field(compare=False)
    end: int = field(compare=False)

    def overlaps(self, other: Extent) -> bool:
        return (
            self.path == other.path
            and self.offset < other.offset + len(other.text)
            and other.offset < self.offset + len(self.text)
        )


@dataclass(frozen=True)
class Location:
    fragment: str
    candidates: tuple[Extent, ...]
    problem: str


@dataclass(frozen=True)
class Passage:
    extent: Extent
    owner: str = field(compare=False)
    status: str = field(compare=False)

    @property
    def text(self) -> str:
        return self.extent.text

    @property
    def start(self) -> int:
        return self.extent.start

    @property
    def end(self) -> int:
        return self.extent.end


type Step = tuple[str, str, str, int]
type Trail = tuple[Step, ...]


@dataclass(frozen=True, order=True)
class Reason:
    """Physical provenance, ordered by numeric positions before rendering the route."""

    kind: str
    path: str
    position: int
    route: Trail
    pattern: str = ""
    file: str = ""
    basis: str = ""
    status: str = "active"

    def fields(self) -> dict[str, object]:
        route = []
        for name, path, field_name, position in self.route:
            location = f"invariants[{position}]" if field_name == "invariants" else f"L{position}"
            route.append(f"{name}@{path}#{location}")
        return {
            "kind": self.kind,
            "path": self.path,
            "index" if self.kind == "path" else "line": self.position,
            "route": " -> ".join(route),
            "basis": self.basis,
            "status": self.status,
            **({"pattern": self.pattern, "file": self.file} if self.kind == "path" else {}),
        }


@dataclass
class Declaration:
    line: int
    heading: str
    fields: dict[str, list[str]] = field(default_factory=dict)
    links: list[tuple[str, int, str]] = field(default_factory=list)

    def one(self, name: str) -> str:
        values = self.fields.get(name, [])
        return values[0] if len(values) == 1 else ""

    @property
    def scope(self) -> str:
        if "Scope" not in self.fields and "Choice" not in self.fields:
            return self.heading
        return self.one("Scope")

    @property
    def problem(self) -> str:
        for key in ("Choice", "Applies"):
            if "" in self.fields.get(key, []):
                return f"empty {key}"
        return self.choice_problem

    @property
    def choice_problem(self) -> str:
        """An empty sibling link is a gap but cannot invalidate a different passage."""
        for key, values in self.fields.items():
            if key in {"Applies", "Choice"}:
                continue
            if not all(values) or (len(values) > 1 and key != "Premise"):
                return f"empty or duplicate {key}"
        if not is_rule_slug(self.scope):
            return "missing or invalid Scope"
        if "Refines" in self.fields and "Choice" not in self.fields:
            return "missing local Choice for refinement"
        if self.fields.keys() & {"Choice", "Subject", "Owning area"} and not is_rule_slug(self.one("Subject")):
            return "missing or invalid Subject"
        if "Owning area" in self.fields and not is_rule_slug(self.one("Owning area")):
            return "invalid Owning area"
        if "Choice" in self.fields and not self.one("Basis"):
            return "missing Basis"
        if "Choice" not in self.fields and "Applies" not in self.fields:
            return "missing Choice or Applies"
        return ""


@dataclass
class Source:
    name: str
    namespace: str
    path: str
    area: str
    feature: bool
    status: str
    lines: list[str]
    rules: tuple[Rule, ...]
    declarations: list[Declaration] = field(default_factory=list)
    headings: list[tuple[int, str]] = field(default_factory=list)
    invariant_targets: list[str] = field(default_factory=list)
    # Invalid typed edges can identify a selected subject, but never grant adoption.
    invariant_problems: list[tuple[str, str]] = field(default_factory=list)

    def scan(self, text: str) -> None:
        """Read contiguous fields in visible Markdown. A citation alone never starts an adoption."""
        start, first = body_start(text)
        heading = ""
        block = None
        last = 0
        for line in visible_lines(text, start=start, first_line=first):
            heading_text = line.text.lstrip() if PURPOSE_HEADING.fullmatch(line.text) else line.text
            if match := _HEADING.fullmatch(heading_text):
                heading = rule_slug(match[1])
                self.headings.append((line.number, heading))
            key, colon, _ = line.text.partition(":")
            if not colon or key not in _FIELDS:
                continue
            if block is None or last + 1 != line.number:
                block = Declaration(line.number, heading)
                self.declarations.append(block)
            value = self.lines[line.number - 1].partition(":")[2].strip()
            block.fields.setdefault(key, []).append(value)
            if key == "Applies":
                block.links.append((key, line.number, value))
            last = line.number
        self.declarations = [
            block
            for block in self.declarations
            if block.fields.keys() & {"Subject", "Choice", "Applies", "Owning area", "Refines"}
        ]

    def _ranges(self, slug: str) -> Iterator[tuple[int, int]]:
        for rule in self.rules:
            if rule.slug == slug:
                yield rule.line, rule.end_line
        for position, (line, name) in enumerate(self.headings):
            if name == slug:
                following = [number for number, _ in self.headings[position + 1 : position + 2]]
                following.extend(block.line for block in self.declarations if block.line > line)
                start, end = line + 1, min(following, default=len(self.lines) + 1) - 1
                while start <= end and not self.lines[start - 1].strip():
                    start += 1
                while end >= start and not self.lines[end - 1].strip():
                    end -= 1
                yield start, end

    def _owner_status(self, fragment: str, start: int, end: int) -> tuple[str, str]:
        """Use the containing rule after narrowing. Never give mixed evidence a single status."""
        statuses = set()
        cursor = start
        for rule in self.rules:
            if rule.end_line < start or rule.line > end:
                continue
            status = "planned" if self.status == "planned" else rule.marker or self.status
            if rule.line <= start and end <= rule.end_line:
                if not is_rule_slug(rule.slug):
                    raise ValueError(f"invalid rule owner at {self.path}:{rule.line}")
                if len(list(self._ranges(rule.slug))) != 1:
                    raise ValueError(f"ambiguous rule owner {self.name}#{rule.slug}")
                return f"{self.name}#{rule.slug}", status
            if any(line.strip() for line in self.lines[cursor - 1 : rule.line - 1]):
                statuses.add(self.status)
            statuses.add(status)
            cursor = rule.end_line + 1
        if any(line.strip() for line in self.lines[cursor - 1 : end]):
            statuses.add(self.status)
        if len(statuses) > 1:
            raise ValueError(f"mixed statuses in {self.name}{fragment}, narrow to one clause")
        return self.name + fragment, next(iter(statuses), self.status)

    def locate(self, locator: str) -> Location:
        """Retain every possible physical match, including overlapping occurrences in ambiguous claims."""
        prefix, narrow, suffix = locator.partition("|")
        fragment = prefix.strip()
        clause = suffix.removeprefix(" ")
        slug = fragment.removeprefix("#")
        spans = list(self._ranges(slug)) if is_rule_slug(slug) else []
        candidates = []
        for start, end in spans:
            text = "\n".join(self.lines[start - 1 : end])
            offset = sum(len(line) + 1 for line in self.lines[: start - 1])
            if narrow and clause:
                position = text.find(clause)
                while position != -1:
                    line = start + text.count("\n", 0, position)
                    candidates.append(Extent(self.path, offset + position, clause, line, line))
                    position = text.find(clause, position + 1)
            elif text:
                candidates.append(Extent(self.path, offset, text, start, end))
        problem = ""
        if not fragment.startswith("#") or len(spans) != 1:
            problem = f"missing or ambiguous passage {self.name}{fragment}"
        elif len(candidates) != 1 or (narrow and (not clause or not locator.startswith(fragment + " | "))):
            problem = f"empty passage or ambiguous clause {self.name}{fragment}"
        return Location(fragment, tuple(candidates), problem)

    def claims(self) -> Iterator[tuple[Declaration, Location]]:
        for block in self.declarations:
            for locator in block.fields.get("Choice", []):
                yield block, self.locate(locator)

    def premise_claims(self, fact: Extent, mode: str) -> Iterator[tuple[Declaration, Location]]:
        """Prefer the consuming mode only where its claims cover the quoted text."""
        # Keep physical offsets. Whitespace between independent claims needs no proof.
        remaining = [(fact.offset + m.start(), fact.offset + m.end()) for m in re.finditer(r"\S+", fact.text)]
        alternatives = []
        for block, location in self.claims():
            spans = [span for span in location.candidates if fact.overlaps(span)]
            if not spans:
                continue
            if block.scope not in {"all", mode} and is_rule_slug(block.scope):
                alternatives.append((block, location, spans))
                continue
            # Validate even ambiguous and malformed applicable claims. A failed
            # claim stops the proof before its text can displace an alternative.
            yield block, location
            for span in spans:
                start, end = span.offset, span.offset + len(span.text)
                remaining = [
                    interval
                    for left, right in remaining
                    for interval in ((left, min(right, start)), (max(left, end), right))
                    if interval[0] < interval[1]
                ]
        for block, location, spans in alternatives:
            if any(
                left < span.offset + len(span.text) and span.offset < right
                for left, right in remaining
                for span in spans
            ):
                yield block, location

    def validate(self, location: Location) -> Passage:
        if location.problem:
            raise ValueError(location.problem)
        (extent,) = location.candidates
        owner, status = self._owner_status(location.fragment, extent.start, extent.end)
        return Passage(extent, owner, status)

    def passage(self, locator: str) -> Passage:
        """A single rule or heading body, optionally narrowed to an exact unique clause."""
        return self.validate(self.locate(locator))
