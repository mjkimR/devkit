"""Settle the base-merge conflicts that only handoff ID rewrites caused (``CAP-DLV-proposal-handoff`` rules 3-5).

When merging the base into a task worktree stops on conflicts, each unmerged Markdown path of the handoff's rewrite
scan set is classified three-way against the merge base (``services.conflicts``). Where one side's change is ID-only,
the other side wins unchanged: its committed stage is checked out (index and working tree), or its deletion is
staged. Nothing is committed, the merge is never aborted, no merged content is written and no path Git did not leave
unmerged is touched; every other conflict stays as Git left it, for the Host.

The map of declared formal ``SPEC-`` IDs and historical bundles come from the committed trees of ``HEAD`` and
``MERGE_HEAD``, never the working tree: in a modify/delete conflict Git leaves the handed-off ``PROP-`` file on disk,
where it still declares its ID.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from devkit_core.base.usecase import BaseUseCase
from devkit_core.core import run_git, run_git_text
from devkit_core.core.git import run_git_result
from devkit_docs.base.layout import is_spec_anchor
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories.config import captured_docs_config
from devkit_docs.features.documents.repositories.index import SOURCE_DIRECTORIES, is_document_path
from devkit_docs.features.documents.services.workspace import workspace_of

from devkit_spec.features.proposals.models.conflicts import (
    BASE,
    CONFLICT_TYPE,
    CONTENT,
    DELETED,
    NO_BASE,
    OUTSIDE_SCAN,
    TASK,
    UNREADABLE,
    ConflictsRemainNotice,
    MergeNotInProgressError,
    SettledPath,
    SettleResult,
    UnsettledPath,
)
from devkit_spec.features.proposals.services.conflicts import SPEC_PREFIX, decide, scan_reason, side_state
from devkit_spec.features.proposals.services.rewrite import historical_bundles

MERGE_HEAD = "MERGE_HEAD"
HEAD = "HEAD"
REGULAR_MODES = frozenset({"100644", "100755"})
CONFIG = ".devkit/config.toml"

_STAGE_COMMIT = {2: HEAD, 3: MERGE_HEAD}
_ABSENT = (b" missing", b" ambiguous")  # cat-file's answer for a name that resolves to no single object


@dataclass(frozen=True)
class _Stage:
    mode: str
    blob: str


@dataclass
class _Committed:
    """The blob IDs the commits hold at each path: every merge base's (``bases``) and each side's (``sides``, keyed
    by ``(path, stage)``; ``None`` when the commit has no blob there)."""

    bases: dict[str, set[str]]
    sides: dict[tuple[str, int], str | None]


@dataclass
class _Trees:
    """Formal handoff IDs and protected bundle directories from either committed side."""

    declared: set[str]
    historical: set[str]


def _merging(top: Path) -> bool:
    """Whether a merge is in progress: ``MERGE_HEAD`` names a commit."""
    result = run_git_result(top, "rev-parse", "-q", "--verify", f"{MERGE_HEAD}^{{commit}}", ok_returncodes=(0, 1))
    return result.returncode == 0


def _unmerged(top: Path) -> dict[str, dict[int, _Stage]]:
    """``git ls-files -u``: path to its stages."""
    entries: dict[str, dict[int, _Stage]] = {}
    for record in run_git(top, "ls-files", "-u", "-z", "--full-name").split(b"\0"):
        if not record:
            continue
        meta, _, raw_path = record.partition(b"\t")
        mode, blob, stage = meta.decode().split(" ")
        path = raw_path.decode("utf-8", errors="surrogateescape")
        entries.setdefault(path, {})[int(stage)] = _Stage(mode, blob)
    return entries


def _names(names: list[str]) -> bytes:
    """``cat-file`` input: one name per line, path bytes kept as Git gave them (``surrogateescape``)."""
    return "".join(f"{name}\n" for name in names).encode("utf-8", errors="surrogateescape")


def _display(path: str) -> str:
    """``path`` printable: bytes that are not UTF-8 are written as backslash escapes."""
    return path.encode("utf-8", errors="surrogateescape").decode("utf-8", errors="backslashreplace")


def _batch(top: Path, names: list[str]) -> list[bytes | None]:
    """``git cat-file --batch`` for ``names`` (object names, ``<rev>:<path>`` included): each object's bytes, or
    ``None`` when it is missing or not a blob."""
    if not names:
        return []
    output = run_git(top, "cat-file", "--batch", input=_names(names))
    found: list[bytes | None] = []
    position = 0
    for _ in names:
        end = output.index(b"\n", position)
        line = output[position:end]
        position = end + 1
        if line.endswith(_ABSENT):
            found.append(None)
            continue
        _, kind, size = line.rsplit(b" ", 2)
        found.append(output[position : position + int(size)] if kind == b"blob" else None)
        position += int(size) + 1
    return found


def _object_ids(top: Path, names: list[str]) -> list[str | None]:
    """``git cat-file --batch-check`` for ``names``: each object ID, or ``None`` when missing."""
    if not names:
        return []
    output = run_git(top, "cat-file", "--batch-check", input=_names(names))
    found: list[str | None] = []
    for line in output.split(b"\n")[: len(names)]:
        found.append(None if line.endswith(_ABSENT) else line.split(b" ", 1)[0].decode())
    return found


def _snapshot(top: Path, commit: str) -> DocumentIndex:
    """Classify anchors with this side's own companion files, alias declarations and namespace registry."""
    listed = run_git(top, "ls-tree", "-r", "-z", "--full-tree", commit, "--", *SOURCE_DIRECTORIES, CONFIG)
    files: dict[str, str] = {}
    for entry in listed.split(b"\0"):
        if entry:
            meta, _, name = entry.partition(b"\t")
            mode, _, blob = meta.decode().split()
            if mode in REGULAR_MODES:
                files[name.decode("utf-8", errors="surrogateescape")] = blob
    # Use blob IDs in the line-oriented batch protocol, including for paths with newlines.
    names = [name for name in files if is_document_path(name) or name == CONFIG]
    contents = dict(zip(names, _batch(top, [files[name] for name in names]), strict=True))

    def read(path: Path) -> str:
        data = contents[path.relative_to(top).as_posix()]
        if data is None:
            raise OSError(f"missing blob for {path}")
        return data.decode("utf-8")

    config = captured_docs_config(read(top / CONFIG) if CONFIG in files else None)
    return DocumentIndex.load(
        top, files=(top / path for path in files), read=read, namespace_names={ns.name for ns in config.namespaces}
    )


def _trees(top: Path, commits: Iterable[str]) -> _Trees:
    trees = _Trees(set(), set())
    for commit in commits:
        index = _snapshot(top, commit)
        trees.historical.update(historical_bundles(index))
        trees.declared.update(
            document.id
            for document in index.documents
            if is_spec_anchor(document.path)
            and document.id.startswith(SPEC_PREFIX)
            and workspace_of(index, document).kind == "formal"
        )
    return trees


def _conflict_reason(path: str, stages: dict[int, _Stage], committed: _Committed) -> str | None:
    """``no-base`` or ``conflict-type`` when the path is not a content or modify/delete conflict of the committed
    sides: stage 1 must be a merge base's blob at the path (else a rename or a virtual base) and each side's stage its
    commit's blob at the path, or absent when the commit has none."""
    if 1 not in stages:
        return NO_BASE
    if (2 not in stages and 3 not in stages) or path not in committed.bases:
        return CONFLICT_TYPE
    if stages[1].blob not in committed.bases[path]:
        return CONFLICT_TYPE
    for stage in _STAGE_COMMIT:
        if (stages[stage].blob if stage in stages else None) != committed.sides.get((path, stage)):
            return CONFLICT_TYPE
    return None


class SettleConflictsUseCase(BaseUseCase):
    """Application entrypoint for ``devkit spec proposal settle-conflicts``."""

    def execute(self, root: Path) -> SettleResult:
        """Settle the ID-only conflicts of the merge in progress in ``root``'s worktree and stage them."""
        top = Path(run_git_text(root, "rev-parse", "--show-toplevel"))
        if not _merging(top):
            raise MergeNotInProgressError(f"No merge is in progress in {top}; nothing was changed")
        entries = _unmerged(top)
        if not entries:
            return SettleResult()
        bases = run_git_text(top, "merge-base", "--all", HEAD, MERGE_HEAD).split()
        trees = _trees(top, (HEAD, MERGE_HEAD))
        paths = sorted(entries)
        committed = self._committed(top, paths, bases)
        blobs = sorted({stage.blob for stages in entries.values() for stage in stages.values()})
        contents = dict(zip(blobs, _batch(top, blobs), strict=True))

        settled: list[SettledPath] = []
        unsettled: list[UnsettledPath] = []
        for path in paths:
            stages = entries[path]
            reason = UNREADABLE if _display(path) != path else scan_reason(path, trees.historical)
            if reason is None and any(stage.mode not in REGULAR_MODES for stage in stages.values()):
                reason = OUTSIDE_SCAN
            reason = reason or _conflict_reason(path, stages, committed)
            if reason is not None:
                unsettled.append(UnsettledPath(_display(path), reason))
                continue
            base = contents.get(stages[1].blob)
            states = []
            for stage in (2, 3):
                side = stages.get(stage)
                data = contents.get(side.blob) if side else None
                states.append(
                    side_state(
                        path, base or b"", data, trees.declared, same_mode=side is None or side.mode == stages[1].mode
                    )
                )
            kept, reason = decide(states[0], states[1])
            if kept is None:
                unsettled.append(UnsettledPath(path, reason or CONFLICT_TYPE))
                continue
            settled.append(SettledPath(path, kept, CONTENT if (3 if kept == BASE else 2) in stages else DELETED))

        self._stage(top, settled)
        remaining = bool(_unmerged(top))
        notices = [ConflictsRemainNotice(f"{len(unsettled)} unmerged path(s) remain for the Host")] if remaining else []
        return SettleResult(settled, unsettled, remaining, list(notices))

    @staticmethod
    def _committed(top: Path, paths: list[str], bases: list[str]) -> _Committed:
        """Read the blob IDs of ``paths`` in the merge bases and both sides with one ``cat-file --batch-check``."""
        keys: list[tuple[str, str | int]] = []
        names: list[str] = []
        for path in paths:
            if "\n" in path:
                continue  # cat-file reads one name per line; such a path stays a conflict type
            for base in bases:
                keys.append((path, base))
                names.append(f"{base}:{path}")
            for stage, commit in _STAGE_COMMIT.items():
                keys.append((path, stage))
                names.append(f"{commit}:{path}")
        committed = _Committed({}, {})
        for (path, where), blob in zip(keys, _object_ids(top, names), strict=True):
            if isinstance(where, int):
                committed.sides[(path, where)] = blob
            else:
                found = committed.bases.setdefault(path, set())
                if blob:
                    found.add(blob)
        return committed

    @staticmethod
    def _stage(top: Path, settled: list[SettledPath]) -> None:
        """Check out each kept side's committed stage, or stage its deletion; never touch another path."""
        for kept, commit in ((BASE, MERGE_HEAD), (TASK, HEAD)):
            paths = [item.path for item in settled if item.kept == kept and item.result == CONTENT]
            if paths:
                run_git(top, "--literal-pathspecs", "checkout", commit, "--", *paths)
        deleted = [item.path for item in settled if item.result == DELETED]
        if deleted:
            run_git(top, "--literal-pathspecs", "rm", "-q", "-f", "--", *deleted)
