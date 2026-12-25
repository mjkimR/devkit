"""``RULE-shared-marker`` and ``RULE-shared-marker-placement``: markers of shared symbols are correct and shown once.

Shipped by the ``harness`` bundle (preset ``shared-code``). The grammar and the configuration are those of
``devkit shared map`` (``devkit_agt.features.shared``). A rule reports one severity, so what breaks a marker (error) and
where it stands (warning) are two rules.
"""

from __future__ import annotations

import tomllib
from collections import defaultdict
from dataclasses import dataclass, field

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path, validate_pattern
from devkit_agt.features.rules.services.builtins import BaseRule
from devkit_agt.features.shared import (
    SUFFIXES,
    Marker,
    MarkerProblem,
    SharedConfig,
    SharedConfigError,
    contains,
    missing_paths,
    parse_markers,
    shared_config,
    without_links,
)

CONFIG = ".devkit/config.toml"
PATH_FIX = "Correct the path in [[tool.shared.paths]], or remove it with its last symbol"
INPUTS = (CONFIG, *(f"**/*{suffix}" for suffix in SUFFIXES))


@dataclass(frozen=True)
class SharedMarkerSettings:
    exclude: list[str] = field(
        default_factory=lambda: ["**/tests/**", "**/test_*.py", "**/*_test.py", "**/conftest.py"]
    )


def _validate(settings: SharedMarkerSettings) -> None:
    for pattern in settings.exclude:
        validate_pattern(pattern)


def _config(ctx: RuleContext) -> SharedConfig | None:
    """The checked table; ``None`` without one or when devkit itself refuses the file."""
    try:
        return shared_config(tomllib.loads(ctx.cache.read_text(CONFIG)))
    except (FileNotFoundError, tomllib.TOMLDecodeError):
        return None


def _files(rule: BaseRule, ctx: RuleContext) -> list[tuple[str, list[Marker], list[MarkerProblem]]]:
    """The files with markers or broken marker lines, those the rule excludes left out."""
    found = []
    for path in without_links(ctx.cache.find_files(ctx.workspace_root, extensions=SUFFIXES)):
        name = ctx.cache.relative_name(path)
        settings: SharedMarkerSettings = ctx.settings(rule, name)
        if any(match_path(pattern, name) for pattern in settings.exclude):
            continue
        markers, problems = parse_markers(ctx.cache.read_text(path), name)
        if markers or problems:
            found.append((name, markers, problems))
    return found


def _meet(one: frozenset[str | None], other: frozenset[str | None]) -> bool:
    """Whether a task can see the paths of both ``for`` sets: a path without ``for``, or one directory in the other."""
    return any(a is None or b is None or contains(a, b) or contains(b, a) for a in one for b in other)


class SharedMarkerRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-shared-marker",
            name="shared-marker",
            description="A marker of a shared symbol is well formed, names a configured topic and matches its definition.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            settings=SharedMarkerSettings(),
            guide="guide.md",
            inputs=INPUTS,
        )

    def validate_settings(self, settings: SharedMarkerSettings) -> None:
        _validate(settings)

    def check(self, ctx: RuleContext) -> list[Violation]:
        try:
            config = _config(ctx)
        except SharedConfigError as exc:
            return [Violation(self.id, CONFIG, 1, exc.message, remediation="Correct [tool.shared]")]
        if config is None:
            return []
        found = [
            Violation(self.id, CONFIG, 1, f"[tool.shared] names {path}, which does not exist", remediation=PATH_FIX)
            for path in missing_paths(ctx.workspace_root, config)
        ]
        for name, markers, problems in _files(self, ctx):
            if not ctx.is_file_targeted(name):
                continue
            defects = [
                (item.line, f"Malformed marker: {item.message}", "Correct the marker lines") for item in problems
            ]
            for marker in markers:
                if marker.topic not in config.topics:
                    known = ", ".join(config.topics)
                    message = f"The topic {marker.topic} is not configured (configured: {known})"
                    fix = "Name a configured topic, or add this one to topics in [tool.shared]"
                    defects.append((marker.line, message, fix))
                if marker.declared is not None and marker.declared != marker.symbol:
                    message = f"The marker names {marker.symbol} but stands above {marker.declared}"
                    fix = "Rename the symbol in the marker, or move the marker to its definition"
                    defects.append((marker.line, message, fix))
            found += [Violation(self.id, name, line, message, remediation=fix) for line, message, fix in defects]
        return sorted(found, key=lambda item: (item.file, item.line, item.message))


class SharedMarkerPlacementRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-shared-marker-placement",
            name="shared-marker-placement",
            description="A marker lies under a configured path, and no task sees two markers of one name.",
            phase=Phase.LINTER,
            severity=Severity.WARNING,
            settings=SharedMarkerSettings(),
            guide="guide.md",
            inputs=INPUTS,
        )

    def validate_settings(self, settings: SharedMarkerSettings) -> None:
        _validate(settings)

    def check(self, ctx: RuleContext) -> list[Violation]:
        try:
            config = _config(ctx)
        except SharedConfigError:
            return []  # RULE-shared-marker reports it
        if config is None:
            return []
        found: list[Violation] = []
        # Per symbol: each marker with the ``for`` directories of its paths, ``None`` for a path that every task sees.
        places: dict[str, list[tuple[str, int, frozenset[str | None]]]] = defaultdict(list)
        for name, markers, _ in _files(self, ctx):
            for marker in markers:
                targets = frozenset(entry.target for entry in config.holding(name))
                if targets:
                    places[marker.symbol].append((name, marker.line, targets))
                elif ctx.is_file_targeted(name):
                    message = f"The marker of {marker.symbol} lies outside the configured paths, so no map shows it"
                    fix = "Add its path to [[tool.shared.paths]], or remove the marker"
                    found.append(Violation(self.id, name, marker.line, message, remediation=fix))
        for symbol, items in places.items():
            for name, line, targets in items:
                others = [
                    f"{file}:{at}" for file, at, seen in items if (file, at) != (name, line) and _meet(targets, seen)
                ]
                if others and ctx.is_file_targeted(name):
                    message = f"{symbol} is also marked at {', '.join(sorted(others))}, and one task sees both"
                    fix = "Rename one symbol, limit one path with for, or remove a marker"
                    found.append(Violation(self.id, name, line, message, remediation=fix))
        return sorted(found, key=lambda item: (item.file, item.line, item.message))
