"""The workspace fingerprint: a digest of HEAD, the index and the working tree, read without writing Git state.

The digest covers, in order, the HEAD commit (empty when HEAD is unborn), ``git status --porcelain=v1 -uall
--no-renames``, the staged and the unstaged binary diff, and the path and content of every untracked, not ignored
file; it is ``sha256:`` and the first 16 hex digits. The unstaged diff is read with ``git diff-files``, which compares
without refreshing the index (a file whose timestamps changed but whose content did not adds nothing). Outside a Git work tree it is ``not-git``.

Every Git read runs with ``--no-optional-locks`` (no index refresh, so no ``index.lock``), without fsmonitor,
textconv or external diff drivers, and never writes an object. Repository-locating ``GIT_*`` variables a caller
inherited (a hook's ``GIT_DIR``) are dropped, so the digest is always of ``--cd``. A Git read that fails is
``CODEX_GIT_FAILED``: no digest is computed from a partial read.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path

from devkit_dispatch.features.codex.models.errors import CodexGitFailedError

NOT_GIT = "not-git"
GIT_TIMEOUT = 60.0
_DROPPED = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_NAMESPACE",
    "GIT_PREFIX",
)
_READ_ONLY = ("--no-optional-locks", "-c", "core.fsmonitor=false")
_NOT_A_REPOSITORY = "not a git repository"


def _environment() -> dict[str, str]:
    env = {key: value for key, value in os.environ.items() if key not in _DROPPED}
    env.update({"LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"})
    return env


def _run(workdir: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    command = ("git", *_READ_ONLY, *args)
    try:
        return subprocess.run(
            command,
            cwd=workdir,
            env=_environment(),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=False,
            timeout=GIT_TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:
        raise CodexGitFailedError(
            f"git {args[0]} timed out after {GIT_TIMEOUT:.0f}s in {workdir}", target_files=[str(workdir)]
        ) from exc
    except OSError as exc:
        raise CodexGitFailedError(f"git cannot be run: {exc}", target_files=[str(workdir)]) from exc


def _read(workdir: Path, *args: str) -> bytes:
    completed = _run(workdir, *args)
    if completed.returncode != 0:
        stderr = completed.stderr.decode("utf-8", errors="replace").strip()
        raise CodexGitFailedError(
            f"git {args[0]} failed in {workdir}: {stderr or f'exit status {completed.returncode}'}",
            f"Command: git {' '.join(args)}",
            target_files=[str(workdir)],
        )
    return completed.stdout


def is_git_worktree(workdir: Path) -> bool:
    """Whether ``workdir`` is inside a Git work tree; a Git failure other than "not a repository" raises."""
    completed = _run(workdir, "rev-parse", "--is-inside-work-tree")
    if completed.returncode == 0:
        return completed.stdout.strip() == b"true"
    stderr = completed.stderr.decode("utf-8", errors="replace")
    if _NOT_A_REPOSITORY in stderr.lower():
        return False
    raise CodexGitFailedError(
        f"git rev-parse failed in {workdir}: {stderr.strip() or f'exit status {completed.returncode}'}",
        target_files=[str(workdir)],
    )


def head_commit(workdir: Path) -> str:
    """The HEAD commit ID, or ``""`` when HEAD is unborn (a branch with no commit yet)."""
    completed = _run(workdir, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    if completed.returncode == 0:
        return completed.stdout.decode("ascii", errors="replace").strip()
    # HEAD resolves to nothing: unborn only when it names a branch that does not exist yet.
    branch = _run(workdir, "symbolic-ref", "--quiet", "HEAD")
    if branch.returncode == 0:
        ref = branch.stdout.decode("utf-8", errors="surrogateescape").strip()
        if not _read(workdir, "for-each-ref", "--count=1", "--format=%(refname)", ref).strip():
            return ""
    raise CodexGitFailedError(f"git cannot resolve HEAD in {workdir}", target_files=[str(workdir)])


def workspace_fingerprint(workdir: Path) -> str:
    """The fingerprint of the resolved ``workdir``, or ``not-git`` outside a Git work tree."""
    resolved = workdir.resolve()
    if not is_git_worktree(resolved):
        return NOT_GIT
    digest = hashlib.sha256()
    digest.update(b"HEAD\0" + head_commit(resolved).encode("ascii") + b"\0")
    status = _read(resolved, "status", "--porcelain=v1", "-uall", "--no-renames")
    digest.update(b"STATUS\0" + status + b"\0")
    for label, args in (
        (b"DIFF_CACHED\0", ("diff", "--cached", "--no-ext-diff", "--no-textconv", "--no-color", "--binary")),
        # Plumbing: `git diff` would refresh and rewrite the index even under --no-optional-locks.
        (b"DIFF_WORKTREE\0", ("diff-files", "-p", "--no-ext-diff", "--no-textconv", "--no-color", "--binary")),
    ):
        digest.update(label + _read(resolved, *args) + b"\0")
    untracked = _read(resolved, "ls-files", "--others", "--exclude-standard", "-z")
    if untracked:
        digest.update(b"UNTRACKED\0")
        for raw in sorted(untracked.split(b"\0")):
            if not raw:
                continue
            digest.update(raw + b"\0")
            candidate = resolved / raw.decode("utf-8", errors="surrogateescape")
            try:
                if candidate.is_symlink():
                    digest.update(b"L\0" + os.fsencode(os.readlink(candidate)))
                elif candidate.is_file():
                    digest.update(b"F\0")
                    with candidate.open("rb") as handle:
                        for chunk in iter(lambda: handle.read(65536), b""):
                            digest.update(chunk)
            except OSError:
                digest.update(b"E\0")
            digest.update(b"\0")
    return f"sha256:{digest.hexdigest()[:16]}"
