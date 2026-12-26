"""The form of ``contract`` marks and the counting of a marked test, judged from mark forms only.

``rule_arguments`` checks one ``contract`` mark: one or more positional strings, each a rule ID ``<document
ID>#<fragment>`` by the citation grammar (``models.ids.split_citation``); resolution is left to the document index.
``counting`` classifies a test by its ``skip``, ``skipif`` and ``xfail`` marks without evaluating any condition
(``ADR-collected-rule-evidence``).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.evidence.models.errors import ContractMarkerInvalidError
from devkit_docs.features.evidence.models.evidence import SKIP, XFAIL, MarkUse


@dataclass(frozen=True)
class FormProblem:
    """A malformed part of a ``contract`` mark: the argument as shown (``-`` for none) and its error."""

    argument: str
    error: ContractMarkerInvalidError


_NO_ARGUMENT = "-"


def _keyword_shown(key: str, value: object) -> str:
    return f"{key}={value!r}"


def _argument_shown(argument: object) -> str:
    return argument if isinstance(argument, str) else repr(argument)


def shown_parts(mark: MarkUse) -> list[str]:
    """Every part of ``mark`` as a problem shows it, in written order: ``-`` for no argument, each keyword, each
    positional argument."""
    parts = [] if mark.args or mark.keywords else [_NO_ARGUMENT]
    parts += [_keyword_shown(key, value) for key, value in mark.keywords.items()]
    parts += [_argument_shown(argument) for argument in mark.args]
    return parts


def rule_arguments(mark: MarkUse) -> tuple[tuple[str, ...], tuple[FormProblem, ...]]:
    """The arguments of ``mark`` written as rule IDs, in order, and a problem for every other part."""
    problems: list[FormProblem] = []
    if not mark.args and not mark.keywords:
        problems.append(_problem(_NO_ARGUMENT, "contract() names no rule ID"))
    for key, value in mark.keywords.items():
        problems.append(
            _problem(_keyword_shown(key, value), f"keyword argument {key} is not accepted; pass rule IDs positionally")
        )
    rules: list[str] = []
    for argument in mark.args:
        if not isinstance(argument, str):
            problems.append(_problem(_argument_shown(argument), f"{argument!r} is not a string"))
        elif (problem := rule_id_problem(argument)) is not None:
            problems.append(_problem(argument, problem))
        else:
            rules.append(argument)
    return tuple(rules), tuple(problems)


def rule_id_problem(written: str) -> str | None:
    """Why ``written`` is not a rule ID ``<document ID>#<slug>`` by the citation grammar, or ``None`` when it is one."""
    if split_citation(written) is not None:
        return None
    reason = "names a document without a rule fragment" if "#" not in written else "is not a rule ID"
    return f"{written} {reason}; expected <document ID>#<slug>"


def _problem(argument: str, message: str) -> FormProblem:
    return FormProblem(argument, ContractMarkerInvalidError(f"contract marker: {message}"))


def _has_condition(mark: MarkUse) -> bool:
    return bool(mark.args) or "condition" in mark.keywords


def counting(marks: Sequence[MarkUse]) -> tuple[bool, str | None, bool]:
    """``(counted, reason, conditional)`` of a test carrying ``marks``: a ``skip`` mark excludes it with reason
    ``skip``, else an ``xfail`` mark with no condition with reason ``xfail``; a ``skipif`` mark or an ``xfail`` mark with
    a condition (positional, or the ``condition`` keyword) makes it ``conditional``."""
    names = [mark.name for mark in marks]
    conditional = any(mark.name == "skipif" or (mark.name == XFAIL and _has_condition(mark)) for mark in marks)
    if SKIP in names:
        return False, SKIP, conditional
    if any(mark.name == XFAIL and not _has_condition(mark) for mark in marks):
        return False, XFAIL, conditional
    return True, None, conditional
