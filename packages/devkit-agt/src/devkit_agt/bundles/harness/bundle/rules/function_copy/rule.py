"""``RULE-function-copy``: a Python top-level function has no equal copy without a reason.

Shipped by the ``harness`` bundle (preset ``shared-code``). ``equality.py`` says when two functions are equal. A comment
``# [SEPARATE: <path>#<symbol> reason="..."]`` above a deliberate copy keeps the reason with the code.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from devkit_agt.features.rules import (
    FileFactsDescriptor,
    Phase,
    RuleContext,
    Severity,
    Violation,
    capture_facts_dependency,
    match_path,
    validate_pattern,
)
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_agt.features.shared import SEPARATE, comment_lines, marker_line, parse_fields, without_links

from .equality import SOURCE, Function, decode, encode, extract

FACTS = FileFactsDescriptor(
    "RULE-function-copy",
    1,
    (capture_facts_dependency("RULE-function-copy.rule", __file__, module_name=__name__), SOURCE),
    extract,
    encode,
    decode,
)

REMEDIATION = (
    "Keep one owner that every caller may import and remove the copy. If the copy is deliberate, write"
    ' # [SEPARATE: <path>#<symbol> reason="..."] above it'
)


@dataclass(frozen=True)
class FunctionCopySettings:
    min_nodes: int = 30  # a function with a smaller compared tree is ignored
    exclude: list[str] = field(
        default_factory=lambda: ["**/tests/**", "**/test_*.py", "**/*_test.py", "**/conftest.py"]
    )


@dataclass(frozen=True)
class _Entry:
    """A function of a file; ``key`` is how a message or a comment names it. One file may repeat a key."""

    file: str
    function: Function

    @property
    def key(self) -> str:
        return f"{self.file}#{self.function.name}"


@dataclass(frozen=True)
class _Reason:
    """A ``SEPARATE`` comment: ``owner`` is the function below it, ``target`` the named one; ``problem`` breaks it."""

    file: str
    line: int
    owner: _Entry | None = None
    target: str = ""
    problem: str = ""


def _reasons(text: str, name: str, functions: tuple[Function, ...]) -> list[_Reason]:
    if f"[{SEPARATE}:" not in text:
        return []
    comments = comment_lines(text, name)
    starts = {item.start: item for item in functions}
    found: list[_Reason] = []
    for line, comment in comments.items():
        parsed = marker_line(comment)
        if parsed is None or parsed[0] != SEPARATE:
            continue
        below = line + 1
        while below in comments:
            below += 1
        owner = starts.get(below)
        if owner is None:
            found.append(_Reason(name, line, problem="it stands directly above no top-level function"))
            continue
        try:
            target, fields = parse_fields(SEPARATE, parsed[1], frozenset({"reason"}))
            if not fields.get("reason", "").strip():
                raise ValueError(f"the {SEPARATE} line needs reason")
            if "#" not in target:
                raise ValueError(f"the {SEPARATE} line must name <path>#<symbol>")
        except ValueError as exc:
            found.append(_Reason(name, line, problem=str(exc)))
        else:
            found.append(_Reason(name, line, _Entry(name, owner), target))
    return found


class FunctionCopyRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-function-copy",
            name="function-copy",
            description="A Python top-level function has no equal copy without a reason.",
            phase=Phase.LINTER,
            severity=Severity.WARNING,
            settings=FunctionCopySettings(),
            guide="guide.md",
            inputs=("**/*.py",),
        )

    def validate_settings(self, settings: FunctionCopySettings) -> None:
        if settings.min_nodes < 1:
            raise ValueError("min_nodes must be at least 1")
        for pattern in settings.exclude:
            validate_pattern(pattern)

    def check(self, ctx: RuleContext) -> list[Violation]:
        entries: list[_Entry] = []
        reasons: list[_Reason] = []
        compared: list[str] = []
        skipped: set[str] = set()
        complete = True
        for path in without_links(ctx.cache.find_files(ctx.workspace_root, extensions=(".py",))):
            name = ctx.cache.relative_name(path)
            settings: FunctionCopySettings = ctx.settings(self, name)
            if any(match_path(pattern, name) for pattern in settings.exclude):
                skipped.add(name)
                continue
            try:
                facts = ctx.cache.get_file_facts(path, FACTS)
            except (SyntaxError, ValueError):
                skipped.add(name)
                complete = False
                continue  # the linter of the language reports it
            compared.append(name)
            entries += [_Entry(name, item) for item in facts]
            reasons += _reasons(ctx.cache.read_text(path), name, facts)
        if complete:
            ctx.cache.complete_file_facts(FACTS, compared)
        found = self._copies(ctx, entries, reasons) + self._stale(ctx, entries, reasons, skipped)
        return sorted(found, key=lambda item: (item.file, item.line, item.message))

    def _copies(self, ctx: RuleContext, entries: list[_Entry], reasons: list[_Reason]) -> list[Violation]:
        accepted = {(item.owner, item.target) for item in reasons if item.owner}
        groups: dict[str, list[_Entry]] = defaultdict(list)
        for entry in entries:
            if entry.function.nodes >= ctx.settings(self, entry.file).min_nodes:
                groups[entry.function.digest].append(entry)
        found: list[Violation] = []
        for group in groups.values():
            for entry in group:
                others = sorted(
                    other.key
                    for other in group
                    if other != entry and (entry, other.key) not in accepted and (other, entry.key) not in accepted
                )
                if others and ctx.is_file_targeted(entry.file):
                    message = f"{entry.function.name} is equal to {', '.join(others)}"
                    found.append(Violation(self.id, entry.file, entry.function.line, message, remediation=REMEDIATION))
        return found

    def _stale(
        self, ctx: RuleContext, entries: list[_Entry], reasons: list[_Reason], skipped: set[str]
    ) -> list[Violation]:
        digests: dict[str, set[str]] = defaultdict(set)
        for entry in entries:
            digests[entry.key].add(entry.function.digest)
        found: list[Violation] = []
        for reason in reasons:
            problem = reason.problem
            if reason.owner:
                if reason.target.partition("#")[0] in skipped:
                    problem = f"the file of {reason.target} is not compared"
                elif reason.target not in digests:
                    problem = f"{reason.target} does not exist"
                elif reason.owner.function.digest not in digests[reason.target]:
                    problem = f"{reason.target} is no longer equal"
            if problem and ctx.is_file_targeted(reason.file):
                found.append(
                    Violation(
                        self.id,
                        reason.file,
                        reason.line,
                        f"The {SEPARATE} comment does not apply: {problem}",
                        remediation="Correct the comment, or remove it when there is no copy left",
                    )
                )
        return found
