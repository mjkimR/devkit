"""The form of ``contract`` marks and the counting of a marked test, judged from mark forms only.

``rule_arguments`` checks one ``contract`` mark: one or more positional strings, each a rule ID ``<CAP ID>#<fragment>``
by the citation grammar (``models.ids.split_citation``); resolution is left to the document index. ``counting``
classifies a test by its ``skip``, ``skipif`` and ``xfail`` marks without evaluating any condition
(``ADR-collected-rule-evidence``).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.evidence.models.errors import ContractMarkerInvalidError
from devkit_docs.features.evidence.models.evidence import SKIP, XFAIL, MarkUse

CONTRACT = "contract"


@dataclass(frozen=True)
class FormProblem:
    """A malformed part of a ``contract`` mark: the argument as shown (``-`` for none) and its error."""

    argument: str
    error: ContractMarkerInvalidError


def rule_arguments(mark: MarkUse) -> tuple[tuple[str, ...], tuple[FormProblem, ...]]:
    """The arguments of ``mark`` written as rule IDs, in order, and a problem for every other part."""
    problems: list[FormProblem] = []
    if not mark.args and not mark.keywords:
        problems.append(_problem("-", "contract() names no rule ID"))
    for key, value in mark.keywords.items():
        problems.append(
            _problem(f"{key}={value!r}", f"keyword argument {key} is not accepted; pass rule IDs positionally")
        )
    rules: list[str] = []
    for argument in mark.args:
        if not isinstance(argument, str):
            problems.append(_problem(repr(argument), f"{argument!r} is not a string"))
        elif split_citation(argument) is None:
            reason = "names a document without a rule fragment" if "#" not in argument else "is not a rule ID"
            problems.append(_problem(argument, f"{argument} {reason}; expected <CAP ID>#<slug>"))
        else:
            rules.append(argument)
    return tuple(rules), tuple(problems)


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
