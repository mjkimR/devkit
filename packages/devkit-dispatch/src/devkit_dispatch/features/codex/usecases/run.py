"""Run or resume one headless Codex session and report its filtered result."""

from __future__ import annotations

import contextlib
import os
from pathlib import Path
from typing import IO

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase

from devkit_dispatch.features.codex.models.errors import CodexGitFailedError
from devkit_dispatch.features.codex.models.run import RunRequest, RunResult
from devkit_dispatch.features.codex.models.status import MILESTONES, RunStatus
from devkit_dispatch.features.codex.repositories import fingerprint, process, raw_log, state
from devkit_dispatch.features.codex.repositories import models_cache as models_cache_file
from devkit_dispatch.features.codex.services import arguments, models_cache, stream


class RunCodexUseCase(BaseUseCase):
    """Start a Codex session (``request.session_id`` is ``None``) or resume one.

    Every argument is checked before any lock, process or ``-c`` value; a refusal raises (``ARGUMENT_INVALID``,
    ``CODEX_MODEL_INVALID``, ``CODEX_NOT_INSTALLED``, ``CODEX_STATE_INVALID``, ``CODEX_WRITER_ACTIVE``,
    ``CODEX_GIT_FAILED``) and Codex is never started. Once Codex ran, the result is returned, with ``error`` set
    when the run failed or its end-of-run fingerprint could not be read.
    """

    def execute(self, request: RunRequest) -> RunResult:
        resume = request.session_id is not None
        sandbox = arguments.check_sandbox(request.sandbox)
        add_dirs = arguments.check_add_dirs(sandbox, request.add_dirs)
        effort = arguments.check_effort(request.effort)
        arguments.check_model(request.model)
        session_id = arguments.check_session_id(request.session_id) if request.session_id is not None else None
        workdir = arguments.check_workdir(request.workdir)
        prompt = arguments.check_prompt(request.prompt)
        timeout = arguments.timeout_seconds(request.timeout)
        in_git = fingerprint.is_git_worktree(workdir)
        arguments.check_worktree(request.worktree, resume=resume, sandbox=sandbox, in_git=in_git, workdir=workdir)
        cache_path = models_cache_file.models_cache_path()
        entries = models_cache_file.read_models(cache_path)
        model = arguments.check_model(models_cache.resolve_model(request.model, effort, entries, cache_path))
        executable = process.codex_executable()
        directory = state.state_dir()
        command = arguments.build_command(
            executable,
            workdir=workdir,
            sandbox=sandbox,
            model=model,
            effort=effort,
            in_git=in_git,
            worktree=request.worktree,
            add_dirs=add_dirs,
            session_id=session_id,
        )
        events = stream.StreamFilter(session_id=session_id)
        saved_log: Path | None = None
        with contextlib.ExitStack() as stack:
            locks: list[int] = []
            if sandbox == "workspace-write" and not request.worktree:
                locks.append(stack.enter_context(state.writer_lock(directory, "workspace", str(workdir))))
            if session_id is not None:
                locks.append(stack.enter_context(state.writer_lock(directory, "session", session_id)))
            log: IO[bytes] | None = None
            if request.save_log is not None:
                saved_log, log = raw_log.open_raw_log(request.save_log)
                stack.enter_context(log)
            started = state.now()
            record = RunStatus(
                pid=os.getpid(),
                workspace=str(workdir),
                sandbox=sandbox,
                model=model[:256],
                effort=effort,
                session_id=session_id,
                started_at=started,
                updated_at=started,
            )
            status = stack.enter_context(state.tracked_run(directory, record))

            def on_line(raw: bytes) -> None:
                if log is not None:
                    log.write(raw)
                    log.flush()
                event = events.feed(raw.decode("utf-8", errors="replace"))
                if event is not None:
                    record = status.record.observed(event.type, event.item, events.session_id, state.now())
                    status.update(record, persist=record.last_event in MILESTONES)

            completion = process.run_codex(command, prompt, timeout, on_line, inherited_fds=locks)
            # Read while the writer lock is still held, so the digest is of this run's result.
            try:
                digest: str | None = fingerprint.workspace_fingerprint(workdir)
                git_error: CodexGitFailedError | None = None
            except CodexGitFailedError as exc:
                digest, git_error = None, exc
        error: AdvisoryError | None = stream.classify_failure(
            events, exit_code=completion.exit_code, timed_out=completion.timed_out, stderr=completion.stderr
        )
        final_message = events.final_message.strip()
        if git_error is not None and error is None:
            error = CodexGitFailedError(
                f"the end-of-run fingerprint of {workdir} could not be read: {git_error.message}",
                f"session_id: {events.session_id or 'none'}",
                f"final_message: {final_message}",
                *git_error.details,
                target_files=[str(workdir)],
            )
        return RunResult(
            session_id=events.session_id,
            exit_code=completion.exit_code,
            sandbox=sandbox,
            model=model,
            effort=effort,
            workspace=workdir,
            workspace_fingerprint=digest,
            final_message=final_message,
            error_events=tuple(events.error_events),
            stderr=completion.stderr,
            timed_out=completion.timed_out,
            saved_log=saved_log,
            error=error,
        )
