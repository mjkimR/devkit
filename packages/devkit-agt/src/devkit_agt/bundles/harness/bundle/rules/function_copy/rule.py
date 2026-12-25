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
from devkit_agt.features.shared import SEPARATE, comment_lines, marker_line, parse_fields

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
class _Reason:
    """A ``SEPARATE`` comment: ``owner`` is the function below it, ``target`` the named one; ``problem`` breaks it."""

    line: int
    owner: str | None = None
    target: str | None = None
    problem: str | None = None


def _reasons(text: str, name: str, functions: tuple[Function, ...]) -> list[_Reason]:
    if f"[{SEPARATE}:" not in text:
        return []
    comments = comment_lines(text, name)
    starts = {item.start: item.name for item in functions}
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
            found.append(_Reason(line, problem="it stands directly above no top-level function"))
            continue
        try:
            target, fields = parse_fields(SEPARATE, parsed[1], frozenset({"reason"}))
            if not fields.get("reason", "").strip():
                raise ValueError(f"the {SEPARATE} line needs reason")
            if "#" not in target:
                raise ValueError(f"the {SEPARATE} line must name <path>#<symbol>")
        except ValueError as exc:
            found.append(_Reason(line, problem=str(exc)))
        else:
            found.append(_Reason(line, f"{name}#{owner}", target))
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
        functions: dict[str, tuple[str, Function]] = {}
        reasons: list[tuple[str, _Reason]] = []
        paths: list[str] = []
        complete = True
        for path in ctx.cache.find_files(ctx.workspace_root, extensions=(".py",)):
            name = ctx.cache.relative_name(path)
            settings: FunctionCopySettings = ctx.settings(self, name)
            if any(match_path(pattern, name) for pattern in settings.exclude):
                continue
            try:
                facts = ctx.cache.get_file_facts(path, FACTS)
            except (SyntaxError, ValueError):
                complete = False
                continue  # the linter of the language reports it
            paths.append(name)
            functions |= {f"{name}#{item.name}": (name, item) for item in facts}
            reasons += [(name, item) for item in _reasons(ctx.cache.read_text(path), name, facts)]
        if complete:
            ctx.cache.complete_file_facts(FACTS, paths)
        found = self._copies(ctx, functions, reasons) + self._stale(ctx, functions, reasons)
        return sorted(found, key=lambda item: (item.file, item.line, item.message))

    def _copies(
        self, ctx: RuleContext, functions: dict[str, tuple[str, Function]], reasons: list[tuple[str, _Reason]]
    ) -> list[Violation]:
        accepted = {frozenset((item.owner, item.target)) for _, item in reasons if item.owner and item.target}
        groups: dict[str, list[str]] = defaultdict(list)
        for key, (name, function) in functions.items():
            if function.nodes >= ctx.settings(self, name).min_nodes:
                groups[function.digest].append(key)
        found: list[Violation] = []
        for keys in groups.values():
            for key in keys:
                name, function = functions[key]
                others = sorted(other for other in keys if other != key and frozenset((key, other)) not in accepted)
                if others and ctx.is_file_targeted(name):
                    message = f"{function.name} is equal to {', '.join(others)}"
                    found.append(Violation(self.id, name, function.line, message, remediation=REMEDIATION))
        return found

    def _stale(
        self, ctx: RuleContext, functions: dict[str, tuple[str, Function]], reasons: list[tuple[str, _Reason]]
    ) -> list[Violation]:
        found: list[Violation] = []
        for name, reason in reasons:
            problem = reason.problem
            if problem is None and reason.owner and reason.target:
                if reason.target not in functions:
                    problem = f"{reason.target} does not exist"
                elif functions[reason.owner][1].digest != functions[reason.target][1].digest:
                    problem = f"{reason.target} is no longer equal"
            if problem and ctx.is_file_targeted(name):
                found.append(
                    Violation(
                        self.id,
                        name,
                        reason.line,
                        f"The {SEPARATE} comment does not apply: {problem}",
                        remediation="Correct the comment, or remove it when there is no copy left",
                    )
                )
        return found
