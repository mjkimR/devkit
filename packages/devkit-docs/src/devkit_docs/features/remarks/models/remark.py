"""The volatile remark: its fields, its ID grammar, its signals and its file format (``CAP-DOCS-volatile-remarks``).

A remark file is ``<docs-root>/remarks/<area>/<remark-id>.md``: the directory is the lower-cased area, the stem the
remark ID ``<UTC YYYYMMDDTHHMMSSZ>-<8 lower-case hex>-<slug>``. Its frontmatter holds ``kind`` (one of ``KINDS``),
``targets`` (a non-empty list of document or rule IDs), ``anchors`` (``{path, digest}`` items, possibly none),
``renewals`` (an integer ``>= 0``), ``created_at`` (``YYYY-MM-DD``), optionally ``valid_while`` (one line) and
``tracked_by`` (one document ID), and never ``id`` or ``reconcile_id``; unknown keys are kept. The body is the remark
text. ``parse_remark`` reads one file's text (``RemarkFormatError`` names why it is no remark) and ``render_remark``
writes the frontmatter in field order, unknown keys after the known ones, followed by the body unchanged.
"""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import yaml
from devkit_core.base.errors import FrontmatterError
from devkit_core.core.frontmatter import load_header, locate, scalar

from devkit_docs.features.documents.models.ids import is_id, split_citation

KINDS = ("caveat", "unverified", "diagnostic", "boundary")
SIGNALS = ("drifted", "target-settled", "issue-closed", "unresolved", "area-unknown", "promotion-candidate")
PROMOTION_THRESHOLD = 3

DRIFTED, TARGET_SETTLED, ISSUE_CLOSED, UNRESOLVED, AREA_UNKNOWN, PROMOTION_CANDIDATE = SIGNALS

REMARKS_DIR = "remarks"
SUFFIX = ".md"
README = "README.md"
DIGEST_PREFIX = "sha256:"

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*", re.ASCII)
REMARK_ID = re.compile(
    r"(?P<stamp>[0-9]{8}T[0-9]{6}Z)-(?P<token>[0-9a-f]{8})-(?P<slug>[a-z0-9]+(?:-[a-z0-9]+)*)", re.ASCII
)
_AREA_DIR = re.compile(r"[a-z0-9._-]+", re.ASCII)
_DIGEST = re.compile(r"sha256:[0-9a-f]{64}", re.ASCII)
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", re.ASCII)
_LINE_BREAKS = frozenset("\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029")

KIND, TARGETS, ANCHORS, VALID_WHILE, TRACKED_BY, RENEWALS, CREATED_AT = (
    "kind",
    "targets",
    "anchors",
    "valid_while",
    "tracked_by",
    "renewals",
    "created_at",
)
FIELDS = (KIND, TARGETS, ANCHORS, VALID_WHILE, TRACKED_BY, RENEWALS, CREATED_AT)
REQUIRED = (KIND, TARGETS, ANCHORS, RENEWALS, CREATED_AT)
FORBIDDEN = ("id", "reconcile_id")
CONFLICT_OPENERS = ("<<<<<<< ", ">>>>>>> ")
CONFLICT_SEPARATOR = "======="


class RemarkFormatError(ValueError):
    """The text is no valid remark; the message says why."""


@dataclass(frozen=True)
class Anchor:
    """A file the remark concerns: its workspace-relative POSIX ``path`` and the ``sha256:<hex>`` ``digest`` of its
    content when the remark was written or last renewed."""

    path: str
    digest: str

    def to_dict(self) -> dict[str, str]:
        return {"path": self.path, "digest": self.digest}


@dataclass(frozen=True)
class Remark:
    """One remark file. ``area`` is its directory, ``path`` its workspace-relative path, ``namespace`` ``global`` for
    ``docs/remarks/`` else the namespace whose docs root holds it, ``body`` the text after the frontmatter exactly as
    written, ``extra`` the unknown frontmatter keys in file order."""

    id: str
    area: str
    kind: str
    targets: tuple[str, ...]
    anchors: tuple[Anchor, ...]
    renewals: int
    created_at: str
    valid_while: str | None
    tracked_by: str | None
    body: str
    path: str
    namespace: str
    extra: tuple[tuple[str, Any], ...] = field(default=(), compare=False)

    @property
    def docs_root(self) -> str:
        """The docs root holding the remark: the path above ``remarks/<area>/<file>``."""
        return "/".join(self.path.split("/")[:-3])


@dataclass(frozen=True)
class Signal:
    """One signal of a remark: its ``name`` (one of ``SIGNALS``), what caused it and the authored change that settles
    it."""

    name: str
    detail: str
    fix: str


@dataclass(frozen=True)
class RemarkView:
    """A remark with its signals in ``SIGNALS`` order."""

    remark: Remark
    signals: tuple[Signal, ...]

    @property
    def signal_names(self) -> list[str]:
        return [signal.name for signal in self.signals]

    def to_dict(self) -> dict[str, object]:
        """``id``, ``area``, ``kind``, ``targets``, ``anchors``, ``signals`` (names), ``renewals``, ``valid_while``,
        ``tracked_by`` and ``path``, in that order."""
        remark = self.remark
        return {
            "id": remark.id,
            "area": remark.area,
            "kind": remark.kind,
            "targets": list(remark.targets),
            "anchors": [anchor.to_dict() for anchor in remark.anchors],
            "signals": self.signal_names,
            "renewals": remark.renewals,
            "valid_while": remark.valid_while,
            "tracked_by": remark.tracked_by,
            "path": remark.path,
        }


def is_slug(value: str) -> bool:
    """Whether ``value`` is a remark slug: ``[a-z0-9]`` words joined by single ``-``."""
    return SLUG.fullmatch(value) is not None


def remark_slug(stem: str) -> str | None:
    """The slug of a stem on the remark ID grammar, else ``None``."""
    match = REMARK_ID.fullmatch(stem)
    return match.group("slug") if match is not None else None


def is_remark_id(value: str) -> bool:
    """Whether ``value`` is on the remark ID grammar ``<YYYYMMDDTHHMMSSZ>-<8 lower-case hex>-<slug>``."""
    return REMARK_ID.fullmatch(value) is not None


def new_remark_id(now: dt.datetime, token: str, slug: str) -> str:
    """The remark ID of ``slug`` written at ``now`` (converted to UTC) with the random ``token`` (8 lower-case hex)."""
    return f"{now.astimezone(dt.UTC).strftime('%Y%m%dT%H%M%SZ')}-{token}-{slug}"


def area_directory(area: str) -> str | None:
    """The remark directory of ``area``: lower-cased, one path segment of letters, digits, ``-``, ``_`` and ``.``,
    never ``.`` or ``..``; ``None`` when ``area`` gives no such segment."""
    directory = area.strip().lower()
    if directory in {".", ".."} or _AREA_DIR.fullmatch(directory) is None:
        return None
    return directory


def has_line_break(value: str) -> bool:
    return bool(_LINE_BREAKS.intersection(value))


def has_control_character(value: str) -> bool:
    """Whether ``value`` holds a control character (Unicode category ``Cc``: NUL, tab, line breaks, DEL, C1)."""
    return any(unicodedata.category(character) == "Cc" for character in value)


def is_reference(value: str) -> bool:
    """Whether ``value`` is written as a document ID or a rule citation ``<document ID>#<fragment>``."""
    return is_id(value) or split_citation(value) is not None


def conflict_lines(text: str) -> list[int]:
    """The 1-based numbers of the lines of ``text`` that are merge-conflict markers: a line opened by ``<<<<<<< `` or
    ``>>>>>>> ``, and a line of exactly ``=======`` only when the text also holds such an opener or closer (alone it
    is a setext heading underline)."""
    openers: list[int] = []
    separators: list[int] = []
    for number, line in enumerate(text.split("\n"), start=1):
        bare = line.removesuffix("\r")
        if bare.startswith(CONFLICT_OPENERS):
            openers.append(number)
        elif bare == CONFLICT_SEPARATOR:
            separators.append(number)
    return sorted(openers + separators) if openers else []


def _date(value: object) -> str:
    if isinstance(value, dt.datetime):
        raise RemarkFormatError("created_at is a timestamp, not a date YYYY-MM-DD")
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, str) and _DATE.fullmatch(value):
        try:
            return dt.date.fromisoformat(value).isoformat()
        except ValueError:
            pass
    raise RemarkFormatError("created_at is not a date YYYY-MM-DD")


def _targets(value: object) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise RemarkFormatError("targets is not a non-empty list of IDs")
    for item in value:
        if not isinstance(item, str) or not is_reference(item):
            raise RemarkFormatError(f"targets item {item!r} is not a document or rule ID")
    return tuple(value)


def _anchors(value: object) -> tuple[Anchor, ...]:
    if not isinstance(value, list):
        raise RemarkFormatError("anchors is not a list of {path, digest}")
    anchors = []
    for item in value:
        if not isinstance(item, dict) or set(item) != {"path", "digest"}:
            raise RemarkFormatError("an anchors item is not a mapping of exactly path and digest")
        path, digest = item["path"], item["digest"]
        if not isinstance(path, str) or not path.strip() or has_line_break(path) or has_control_character(path):
            raise RemarkFormatError(
                "an anchor path is not a one-line workspace-relative path without control characters"
            )
        if not isinstance(digest, str) or _DIGEST.fullmatch(digest) is None:
            raise RemarkFormatError(f"the digest of anchor {path} is not sha256:<64 lower-case hex>")
        anchors.append(Anchor(path, digest))
    return tuple(anchors)


def _optional_line(data: Mapping[str, Any], key: str) -> str | None:
    value = data.get(key)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip() or has_line_break(value):
        raise RemarkFormatError(f"{key} is not one line of text")
    return value


def parse_remark(path: str, text: str, namespace: str) -> Remark:
    """The remark at the workspace-relative ``path`` (``<docs-root>/remarks/<area>/<stem>.md``) holding ``text``.

    Raises ``RemarkFormatError`` naming the first reason the text is no remark: a stem off the remark ID grammar,
    merge-conflict marker lines, a missing or unparseable frontmatter, ``id`` or ``reconcile_id``, a required field
    missing or any field malformed.
    """
    parts = path.split("/")
    stem = parts[-1].removesuffix(SUFFIX)
    if not is_remark_id(stem):
        raise RemarkFormatError(f"the file name {stem} is off the remark ID grammar <YYYYMMDDTHHMMSSZ>-<8 hex>-<slug>")
    conflicts = conflict_lines(text)
    if conflicts:
        raise RemarkFormatError(f"merge-conflict marker lines {', '.join(map(str, conflicts))}")
    try:
        block = locate(text)
        if block is None:
            raise RemarkFormatError("no frontmatter block")
        data = load_header(block.header, line_offset=text.count("\n", 0, block.header_start), source="remark")
    except FrontmatterError as exc:
        raise RemarkFormatError(f"the frontmatter does not parse: {exc.message}") from exc
    declared = [key for key in FORBIDDEN if key in data]
    if declared:
        raise RemarkFormatError(f"declares {' and '.join(declared)}; a remark has no document ID")
    missing = [key for key in REQUIRED if key not in data]
    if missing:
        raise RemarkFormatError(f"missing {', '.join(missing)}")
    kind = data[KIND]
    if kind not in KINDS:
        raise RemarkFormatError(f"kind {kind!r} is not one of {', '.join(KINDS)}")
    renewals = data[RENEWALS]
    if type(renewals) is not int or renewals < 0:
        raise RemarkFormatError("renewals is not an integer >= 0")
    tracked_by = _optional_line(data, TRACKED_BY)
    if tracked_by is not None and not is_id(tracked_by):
        raise RemarkFormatError(f"tracked_by {tracked_by!r} is not a document ID")
    return Remark(
        id=stem,
        area=parts[-2],
        kind=kind,
        targets=_targets(data[TARGETS]),
        anchors=_anchors(data[ANCHORS]),
        renewals=renewals,
        created_at=_date(data[CREATED_AT]),
        valid_while=_optional_line(data, VALID_WHILE),
        tracked_by=tracked_by,
        body=text[block.end :],
        path=path,
        namespace=namespace,
        extra=tuple((key, value) for key, value in data.items() if key not in FIELDS),
    )


def _unknown(key: str, value: Any) -> str:
    return yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, default_flow_style=False, width=2**31
    ).removesuffix("\n")


def render_remark(remark: Remark) -> str:
    """The file text of ``remark``: the frontmatter keys ``kind``, ``targets``, ``anchors``, ``valid_while`` and
    ``tracked_by`` (each omitted when absent), ``renewals``, ``created_at``, then the unknown keys, followed by
    ``remark.body`` unchanged."""
    lines = ["---", f"{KIND}: {remark.kind}", f"{TARGETS}:"]
    lines.extend(f"  - {scalar(target)}" for target in remark.targets)
    if remark.anchors:
        lines.append(f"{ANCHORS}:")
        for anchor in remark.anchors:
            lines.extend((f"  - path: {scalar(anchor.path)}", f"    digest: {anchor.digest}"))
    else:
        lines.append(f"{ANCHORS}: []")
    if remark.valid_while is not None:
        lines.append(f"{VALID_WHILE}: {scalar(remark.valid_while)}")
    if remark.tracked_by is not None:
        lines.append(f"{TRACKED_BY}: {scalar(remark.tracked_by)}")
    lines.extend((f"{RENEWALS}: {remark.renewals}", f"{CREATED_AT}: {remark.created_at}"))
    lines.extend(_unknown(key, value) for key, value in remark.extra)
    lines.append("---")
    return "\n".join(lines) + "\n" + remark.body
