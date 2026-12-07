"""Validation of the ``contract`` marks of collected tests against the rules of the project's capabilities."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.features.project.repositories.project import find_project_root

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.evidence.models.evidence import MarkUse
from devkit_docs.features.evidence.services.marks import rule_arguments

MarkedTest = tuple[str, Sequence[MarkUse]]
"""A collected test's node ID and its ``contract`` marks."""


@dataclass(frozen=True)
class MarkerProblem:
    """One invalid argument of a test's ``contract`` marks: the node ID, the argument as shown and its error."""

    node: str
    argument: str
    error: AdvisoryError


@dataclass
class Validation:
    """``rules`` maps each test with a valid argument to its canonical rule IDs (in marker order, without repeats);
    ``problems`` lists every invalid or unresolved argument in collection order, and a test with one keeps the links of
    its valid arguments (``ADR-warning-contract-validation``). ``lookup`` is the error of a failing project lookup:
    then no argument was resolved, ``rules`` is empty and every well-formed argument is a problem carrying it."""

    rules: dict[str, tuple[str, ...]] = field(default_factory=dict)
    problems: list[MarkerProblem] = field(default_factory=list)
    lookup: AdvisoryError | None = None


class ValidateContractMarkersUseCase(BaseUseCase):
    """ValidateContractMarkers execution boundary.

    The project is the devkit project containing ``rootpath`` (pytest's ``rootpath``), found as ``devkit docs``
    commands find it; it and its document index are loaded only when some mark has a well-formed argument, so tests
    without marks never read a project file. A project lookup that raises is recorded as ``lookup`` and makes every
    well-formed argument a problem carrying that error.
    """

    def execute(self, rootpath: Path, tests: Sequence[MarkedTest]) -> Validation:
        validation = Validation()
        written: list[tuple[str, tuple[str, ...]]] = []
        for node, marks in tests:
            found: list[str] = []
            for mark in marks:
                rules, form = rule_arguments(mark)
                found.extend(rules)
                validation.problems.extend(MarkerProblem(node, item.argument, item.error) for item in form)
            written.append((node, tuple(found)))
        if not any(arguments for _, arguments in written):
            return validation
        try:
            index = DocumentIndex.load(find_project_root(rootpath))
        except AdvisoryError as error:
            validation.lookup = error
            for node, arguments in written:
                validation.problems.extend(MarkerProblem(node, argument, error) for argument in arguments)
            _order(validation, tests)
            return validation
        for node, arguments in written:
            canonical: list[str] = []
            for argument in arguments:
                try:
                    document, rule, _ = index.lookup_rule(argument)
                except AdvisoryError as error:
                    validation.problems.append(MarkerProblem(node, argument, error))
                    continue
                canonical.append(DocumentIndex.rule_id(document, rule))
            if canonical:
                validation.rules[node] = tuple(dict.fromkeys(canonical))
        _order(validation, tests)
        return validation


def _shown(mark: MarkUse) -> list[str]:
    """Every part of ``mark`` as a problem shows it, in written order: ``-`` for no argument, each keyword, each
    positional argument."""
    parts = [] if mark.args or mark.keywords else ["-"]
    parts += [f"{key}={value!r}" for key, value in mark.keywords.items()]
    parts += [argument if isinstance(argument, str) else repr(argument) for argument in mark.args]
    return parts


def _order(validation: Validation, tests: Sequence[MarkedTest]) -> None:
    """Sort ``validation.problems`` into collection order: by test, then by the argument's place in its marks."""
    position: dict[tuple[str, str], tuple[int, int]] = {}
    for test, (node, marks) in enumerate(tests):
        for place, part in enumerate(part for mark in marks for part in _shown(mark)):
            position.setdefault((node, part), (test, place))
    validation.problems.sort(key=lambda problem: position.get((problem.node, problem.argument), (len(tests), 0)))
