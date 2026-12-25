"""Explicit choice declarations and exact owner-relative passage locators."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field

from devkit_docs.features.documents.models.ids import is_rule_slug, rule_slug
from devkit_docs.features.documents.models.markdown import body_start, visible_lines
from devkit_docs.features.documents.models.model import Rule

_FIELDS = {"Subject", "Owning area", "Choice", "Scope", "Applies", "Basis", "Refines", "Within", "Premise", "Reasoning"}
_HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")


@dataclass(frozen=True)
class Passage:
    # Identity within a snapshot is physical. A heading and a rule may name the same text.
    path: str
    offset: int
    text: str
    owner: str = field(compare=False)
    start: int = field(compare=False)
    end: int = field(compare=False)
    status: str = field(compare=False)


@dataclass
class Declaration:
    line: int
    heading: str
    fields: dict[str, list[str]] = field(default_factory=dict)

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
        for key, values in self.fields.items():
            if not all(values) or (len(values) > 1 and key not in {"Choice", "Applies", "Premise"}):
                return f"empty or duplicate {key}"
        if not is_rule_slug(self.scope):
            return "missing or invalid Scope"
        if ("Choice" in self.fields or "Owning area" in self.fields) and not is_rule_slug(self.one("Subject")):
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

    def scan(self, text: str) -> None:
        """Read contiguous fields in visible Markdown. A citation alone never starts an adoption."""
        start, first = body_start(text)
        heading = ""
        block = None
        last = 0
        for line in visible_lines(text, start=start, first_line=first):
            if match := _HEADING.fullmatch(line.text):
                heading = rule_slug(match[1])
                self.headings.append((line.number, heading))
            key, colon, _ = line.text.partition(":")
            if not colon or key not in _FIELDS:
                continue
            if block is None or last + 1 != line.number:
                block = Declaration(line.number, heading)
                self.declarations.append(block)
            block.fields.setdefault(key, []).append(self.lines[line.number - 1].partition(":")[2].strip())
            last = line.number
        self.declarations = [
            block
            for block in self.declarations
            if block.fields.keys() & {"Subject", "Choice", "Applies", "Owning area"}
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
                if fragment != "#" + rule.slug and len(list(self._ranges(rule.slug))) != 1:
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

    def passage(self, locator: str) -> Passage:
        """A single rule or heading body, optionally narrowed to an exact unique clause."""
        fragment, narrow, clause = locator.partition(" | ")
        slug = fragment.removeprefix("#")
        spans = list(self._ranges(slug))
        if not fragment.startswith("#") or not is_rule_slug(slug) or len(spans) != 1:
            raise ValueError(f"missing or ambiguous passage {self.name}{fragment}")
        start, end = spans[0]
        text = "\n".join(self.lines[start - 1 : end])
        if not text or (narrow and (not clause or text.count(clause) != 1)):
            raise ValueError(f"empty passage or ambiguous clause {self.name}{fragment}")
        offset = sum(len(line) + 1 for line in self.lines[: start - 1])
        if narrow:
            offset += text.index(clause)
            start += text[: text.index(clause)].count("\n")
            end = start
            text = clause
        owner, status = self._owner_status(fragment, start, end)
        return Passage(self.path, offset, text, owner, start, end, status)
