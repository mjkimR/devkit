"""Values of one ``context check`` run: the parsed record and the check's result."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from devkit.advisory import AdvisoryError


@dataclass(frozen=True)
class Record:
    """The structure of a current-context record: its H1 title, its ``Source:`` value and its H2 headings.

    ``source`` is the text after ``Source:`` on the first non-blank line after the title, or ``None`` when that line is
    no non-empty ``Source:`` line; ``headings`` are the H2 heading texts in file order.
    """

    title: str | None
    source: str | None
    headings: tuple[str, ...]


@dataclass(frozen=True)
class Staleness:
    """The freshness of a record's ``Source``: ``commit`` is the commit to record when ``stale``; ``commits`` lists
    ``<id> <subject>`` of each commit after ``Source`` that changed a path other than the record."""

    stale: bool
    reason: str | None = None
    commit: str | None = None
    commits: tuple[str, ...] = ()


@dataclass(frozen=True)
class ContextCheck:
    """The result of ``context check``: ``errors`` are ``ADAPTIVE_CONTEXT_INVALID`` (or extension refusal) findings,
    ``notices`` the ``ADAPTIVE_CONTEXT_STALE`` warning; ``stale`` is ``None`` when staleness was not evaluated;
    ``commit`` is the commit to record whenever the result names one (stale, or a non-hexadecimal ``Source``) and
    ``None`` otherwise."""

    path: str
    source: str | None
    headings: tuple[str, ...]
    missing: tuple[str, ...]
    stale: bool | None
    commit: str | None
    errors: tuple[AdvisoryError, ...] = field(default_factory=tuple)
    notices: tuple[AdvisoryError, ...] = field(default_factory=tuple)

    @property
    def result(self) -> str:
        return "fail" if self.errors else "pass"

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "source": self.source,
            "result": self.result,
            "stale": self.stale,
            "commit": self.commit,
            "headings": list(self.headings),
            "missing": list(self.missing),
        }
