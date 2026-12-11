"""Argument checks of a Codex run and the ``codex exec`` command line they build.

Every check here runs before any lock, process or ``-c`` value: a refusal is ``ARGUMENT_INVALID`` and Codex is never
started. The effort is interpolated into a TOML string (``model_reasoning_effort="<effort>"``), so its grammar
(``[a-z]+``) is what keeps that value well formed.
"""

from __future__ import annotations

import re
import threading
from pathlib import Path

from devkit.advisory import ArgumentError

from devkit_dispatch.features.codex.models.run import ALLOWED_SANDBOXES

EFFORT = re.compile(r"[a-z]+")
# A session ID or model: one token that cannot start an option.
_TOKEN = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._:/-]{0,255}")
_DURATION = re.compile(r"([0-9]{1,9})([smh]?)")
_UNIT_SECONDS = {"": 1, "s": 1, "m": 60, "h": 3600}


def check_sandbox(sandbox: str) -> str:
    """``sandbox`` when it is ``workspace-write`` or ``read-only``; no sandbox bypass value is accepted."""
    if sandbox not in ALLOWED_SANDBOXES:
        raise ArgumentError(
            f"--sandbox {sandbox!r} is not accepted; Codex runs only as {' or '.join(ALLOWED_SANDBOXES)}",
            target_files=["--sandbox"],
            fix="Pass --sandbox workspace-write or --sandbox read-only",
        )
    return sandbox


def check_add_dirs(sandbox: str, add_dirs: tuple[str, ...]) -> tuple[Path, ...]:
    """The ``--add-dir`` values as absolute paths, in order; refused with ``read-only`` or when one is empty."""
    if add_dirs and sandbox != "workspace-write":
        raise ArgumentError(
            f"--add-dir adds a writable root, which a {sandbox} run cannot have",
            target_files=["--add-dir"],
            fix="Drop --add-dir, or pass --sandbox workspace-write",
        )
    resolved: list[Path] = []
    for value in add_dirs:
        if not value.strip():
            raise ArgumentError("--add-dir is empty", target_files=["--add-dir"], fix="Pass a directory to --add-dir")
        try:
            resolved.append(Path(value).expanduser().resolve())
        except (RuntimeError, OSError) as exc:
            raise ArgumentError(
                f"--add-dir {value}: cannot be resolved: {exc}",
                target_files=["--add-dir"],
                fix="Pass an existing directory to --add-dir",
            ) from exc
    return tuple(resolved)


def check_session_id(session_id: str) -> str:
    """``session_id`` when it is one Codex session ID token, which never reads as an option."""
    if not _TOKEN.fullmatch(session_id):
        raise ArgumentError(
            f"session ID {session_id!r} is not a Codex session ID",
            target_files=["SESSION_ID"],
            fix="Pass the session_id a previous run reported",
        )
    return session_id


def check_model(model: str) -> str:
    """``model`` when it is one model slug or family alias token, which never reads as an option."""
    if not _TOKEN.fullmatch(model):
        raise ArgumentError(
            f"--model {model!r} is not a model slug or family alias",
            target_files=["--model"],
            fix="Pass a model slug or one of the family aliases astra, luna, terra or sol",
        )
    return model


def check_effort(effort: str) -> str:
    """``effort`` when it is one lower-case word (``[a-z]+``)."""
    if not EFFORT.fullmatch(effort):
        raise ArgumentError(
            f"--effort {effort!r} is not a lower-case word",
            target_files=["--effort"],
            fix="Pass a lower-case reasoning effort such as --effort high",
        )
    return effort


def check_workdir(workdir: str | Path) -> Path:
    """``workdir`` resolved, when it is an existing directory; an empty value is refused, never read as ``.``."""
    fix = "Pass an existing directory to --cd"
    if isinstance(workdir, str) and not workdir.strip():
        raise ArgumentError("--cd is empty", target_files=["--cd"], fix=fix)
    try:
        resolved = Path(workdir).expanduser().resolve()
        is_dir = resolved.is_dir()
    except (RuntimeError, OSError) as exc:
        raise ArgumentError(f"--cd {workdir}: cannot be resolved: {exc}", target_files=["--cd"], fix=fix) from exc
    if not is_dir:
        raise ArgumentError(f"--cd {workdir}: not an existing directory", target_files=["--cd"], fix=fix)
    return resolved


def check_prompt(prompt: str) -> str:
    """``prompt`` when it holds more than whitespace."""
    if not prompt.strip():
        raise ArgumentError(
            "the Codex prompt is empty",
            target_files=["--prompt"],
            fix="Pass the prompt with --prompt or pipe it on standard input",
        )
    return prompt


def timeout_seconds(value: str | None) -> int | None:
    """The seconds of a ``--timeout`` duration (``600s``, ``30m``, ``1h`` or bare seconds), or ``None``."""
    if value is None:
        return None
    match = _DURATION.fullmatch(value.strip())
    seconds = int(match.group(1)) * _UNIT_SECONDS[match.group(2)] if match else 0
    if seconds <= 0 or seconds > threading.TIMEOUT_MAX:
        raise ArgumentError(
            f"--timeout {value!r} is not a positive duration a timer can wait for",
            target_files=["--timeout"],
            fix="Pass a positive duration such as --timeout 600s, 30m or 1h",
        )
    return seconds


def check_worktree(worktree: bool, *, resume: bool, sandbox: str, in_git: bool, workdir: Path) -> None:
    """Codex's own ``--worktree`` serves a fresh ``workspace-write`` run of a Git workspace only."""
    if not worktree:
        return
    if resume:
        raise ArgumentError(
            "--worktree cannot be combined with resume", target_files=["--worktree"], fix="Drop --worktree"
        )
    if sandbox != "workspace-write":
        raise ArgumentError(
            "--worktree is only for workspace-write runs",
            target_files=["--worktree"],
            fix="Drop --worktree, or pass --sandbox workspace-write",
        )
    if not in_git:
        raise ArgumentError(
            f"--worktree needs a Git workspace, and {workdir} is not in one",
            target_files=["--cd"],
            fix="Drop --worktree, or pass a Git workspace to --cd",
        )


def build_command(
    executable: str,
    *,
    workdir: Path,
    sandbox: str,
    model: str,
    effort: str,
    in_git: bool,
    worktree: bool,
    add_dirs: tuple[Path, ...],
    session_id: str | None,
) -> list[str]:
    """The ``codex exec`` (or ``codex exec ... resume``) command line; the prompt goes on standard input (``-``)."""
    command = [
        executable,
        "exec",
        "--cd",
        str(workdir),
        "--sandbox",
        sandbox,
        "--model",
        model,
        "-c",
        f'model_reasoning_effort="{check_effort(effort)}"',
    ]
    if not in_git:
        command.append("--skip-git-repo-check")
    if worktree:
        command.append("--worktree")
    for directory in add_dirs:
        command.extend(["--add-dir", str(directory)])
    if session_id is not None:
        command.extend(["resume", "--json", session_id, "-"])
    else:
        command.extend(["--json", "-"])
    return command
