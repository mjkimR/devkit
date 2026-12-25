"""Read a committed document baseline and one candidate without refreshing Git's index."""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from devkit.advisory import Actor, AdvisoryError, Retry
from devkit_agt.features.rules import commit_index
from devkit_core.core import GitError, run_git
from devkit_core.core.git import run_git_result
from devkit_dist.features.project.repositories.project import require_git_toplevel

from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.models.workspace import workflow_record_path
from devkit_docs.features.documents.repositories.config import captured_docs_config
from devkit_docs.features.documents.repositories.index import (
    SOURCE_DIRECTORIES,
    DocumentIndex,
    in_remark_store,
    is_document_path,
)

_CONFIG = ".devkit/config.toml"


@dataclass(frozen=True, slots=True)
class Snapshot:
    identity: str
    files: dict[str, str]
    config: str | None
    layout_paths: tuple[str, ...] = ()


def load(root: Path, snapshot: Snapshot) -> tuple[DocumentIndex, tuple[Namespace, ...]]:
    """Index one captured side with its own settings, never the files on disk."""
    root = root.resolve()
    namespaces = captured_docs_config(snapshot.config).namespaces
    index = DocumentIndex.load(
        root,
        # The capture preserves walk order for diagnostics and duplicate declarations.
        files=(root / path for path in (*snapshot.files, *snapshot.layout_paths)),
        read=lambda path: snapshot.files[path.relative_to(root).as_posix()],
        namespace_names={entry.name for entry in namespaces},
    )
    return index, tuple(namespaces)


def _snapshot(source: str, contents: dict[str, bytes], layout: tuple[str, ...] = ()) -> Snapshot:
    """Hash the exact bytes and supply files in the ordinary walk's files-before-subdirectories order."""
    digest = sha256(source.encode())
    files: dict[str, str] = {}
    for path in sorted(contents, key=lambda name: (name.split("/")[:-1], name.rsplit("/", 1)[-1])):
        data = contents[path]
        digest.update(b"\0" + path.encode() + b"\0" + sha256(data).digest())
        try:
            files[path] = data.decode().replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeDecodeError as exc:
            raise ValueError(f"{path} is not UTF-8") from exc
    config = files.pop(_CONFIG, None)
    for name in sorted(layout):
        digest.update(b"\0layout\0" + name.encode())
    return Snapshot(digest.hexdigest(), files, config, tuple(sorted(layout)))


def _blobs(root: Path, entries: dict[str, bytes]) -> dict[str, bytes]:
    """Batch by object ID, checking each reply since cat-file can succeed with a missing object."""
    if not entries:
        return {}
    request = b"".join(oid + b"\n" for oid in entries.values())
    replies = BytesIO(run_git(root, "cat-file", "--batch", input=request))
    contents: dict[str, bytes] = {}
    for path, oid in entries.items():
        header = replies.readline().split()
        if len(header) != 3 or header[:2] != [oid, b"blob"] or not header[2].isdigit():
            raise ValueError(f"cannot read Git blob for {path}")
        size = int(header[2])
        contents[path] = replies.read(size)
        if len(contents[path]) != size or replies.read(1) != b"\n":
            raise ValueError(f"incomplete Git blob for {path}")
    return contents


def _entries(listing: bytes, layout: list[str], *, staged: bool) -> dict[str, bytes]:
    entries: dict[str, bytes] = {}
    if not listing:
        return entries
    if not listing.endswith(b"\0"):
        raise ValueError("incomplete Git listing")
    for record in listing[:-1].split(b"\0"):
        metadata, raw_path = record.split(b"\t", 1)
        if staged:
            mode, oid, stage = metadata.split()
            if stage != b"0":
                raise ValueError(f"unresolved conflict in {os.fsdecode(raw_path)}")
        else:
            mode, _, oid = metadata.split()
        if mode not in (b"100644", b"100755"):
            continue
        path = os.fsdecode(raw_path)
        if path == _CONFIG or is_document_path(path) or workflow_record_path(path):
            entries[path] = oid
        elif path.startswith("docs/") and not in_remark_store(path) and "/." not in path:
            layout.append(path)
    return entries


def _commit(root: Path) -> str | None:
    result = run_git_result(root, "rev-parse", "--verify", "--quiet", "HEAD", ok_returncodes=(0, 1))
    if result.returncode:
        # Only an absent branch behind a symbolic HEAD is an empty baseline.
        ref = run_git(root, "symbolic-ref", "HEAD").rstrip(b"\n")
        exists = run_git_result(root, "show-ref", "--verify", "--quiet", os.fsdecode(ref), ok_returncodes=(0, 1))
        if exists.returncode != 1 or not ref.startswith(b"refs/heads/"):
            raise ValueError("cannot verify the current branch")
        return None
    return result.stdout.strip().decode("ascii")


def _head(root: Path, commit: str | None) -> Snapshot:
    if commit is None:
        return _snapshot("unborn", {})
    listing = run_git(root, "ls-tree", "-r", "-z", commit, "--", *SOURCE_DIRECTORIES, _CONFIG)
    layout: list[str] = []
    entries = _entries(listing, layout, staged=False)
    return _snapshot(commit, _blobs(root, entries), tuple(layout))


def _staged(root: Path, commit: str | None) -> Snapshot:
    index = commit_index(root)
    selected = index or os.environ.get("GIT_INDEX_FILE")
    # Git silently treats a missing index as empty. Only a new repository may lack its default index.
    if selected is None and commit is not None:
        selected = os.fsdecode(run_git(root, "rev-parse", "--git-path", "index").removesuffix(b"\n"))
    if selected is not None:
        (root / selected).stat()
    layout: list[str] = []
    entries = _entries(run_git(root, "ls-files", "--stage", "-z", index=index), layout, staged=True)
    # Intent-to-add has the same stage and object ID as a real empty file. Compare Git's two
    # interpretations including status: a tracked file removed and added back with -N
    # appears as a modification in one and a deletion in the other.
    diff = ("--no-optional-locks", "diff", "--cached", "--name-status", "-z", "--no-renames")
    base = () if commit is None else (commit,)
    visible = run_git(root, *diff, "--ita-visible-in-index", *base, index=index)
    if visible != run_git(root, *diff, "--ita-invisible-in-index", *base, index=index):
        raise ValueError("stage or remove intent-to-add entries")
    return _snapshot("index", _blobs(root, entries), tuple(layout))


def _optional_mode(path: Path) -> int:
    try:
        return path.lstat().st_mode
    except FileNotFoundError:
        return 0


def _working(root: Path) -> Snapshot:
    contents: dict[str, bytes] = {}
    layout: list[str] = []
    config = root / _CONFIG
    if stat.S_ISDIR(_optional_mode(config.parent)) and stat.S_ISREG(_optional_mode(config)):
        contents[_CONFIG] = config.read_bytes()
    pending = [name for name in SOURCE_DIRECTORIES if stat.S_ISDIR(_optional_mode(root / name))]
    while pending:
        directory = pending.pop()
        with os.scandir(root / directory) as children:
            for child in children:
                if child.name.startswith("."):
                    continue
                relative = f"{directory}/{child.name}"
                mode = child.stat(follow_symlinks=False).st_mode
                if stat.S_ISDIR(mode) and not in_remark_store(relative + "/"):
                    pending.append(relative)
                elif stat.S_ISREG(mode) and (is_document_path(relative) or workflow_record_path(relative)):
                    contents[relative] = Path(child.path).read_bytes()
                elif stat.S_ISREG(mode) and relative.startswith("docs/"):
                    layout.append(relative)
    return _snapshot("working", contents, tuple(layout))


def capture(root: Path, staged: bool) -> tuple[Snapshot, Snapshot]:
    """Capture HEAD and the selected input. The caller repeats the capture to detect a change during its work."""
    side = "HEAD"
    try:
        root = root.resolve()
        if require_git_toplevel(root) != root:
            raise ValueError("use the Git worktree top level as the workspace root")
        commit = _commit(root)
        head = _head(root, commit)
        side = "staged index" if staged else "working tree"
        return head, _staged(root, commit) if staged else _working(root)
    except (GitError, OSError, ValueError) as exc:
        raise AdvisoryError(
            f"Cannot capture {side} for document comparison: {exc}",
            code="DOCS_GRAPH_SNAPSHOT",
            actor=Actor.USER,
            retry=Retry.AFTER_FIX,
            fix=f"Repair the {side} input or its permissions and retry from the Git worktree root.",
        ) from exc
