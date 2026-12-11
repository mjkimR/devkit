"""``devkit codex``: the command group devkit-dispatch mounts under the ``devkit`` command line.

devkit's root group finds it through the ``devkit.commands`` entry point ``codex``. ``run`` and ``resume`` start or
continue one headless ``codex exec`` session and print its filtered result; ``status`` lists the live runs;
``fingerprint`` prints a workspace digest. Text output is sentinel lines (``[CODEX_RUN: ...]``,
``[CODEX_STATUS: ...]``, ``[CODEX_FINGERPRINT: ...]``); ``--format json`` prints one object. A run that started and
failed prints its result first and then its ``CODEX_`` advisory (under ``errors`` in JSON). ``--version`` prints one
``[VERSION: devkit-dispatch <version>]`` line.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import click
from devkit.advisory import ArgumentError
from devkit_dist.adapters.cli import FORMAT_OPTION, Reported, boundary, echo_json, is_json, sentinel, version_option

from devkit_dispatch.features.codex.models.run import ALLOWED_SANDBOXES, RunRequest, RunResult
from devkit_dispatch.features.codex.usecases.fingerprint import FingerprintUseCase
from devkit_dispatch.features.codex.usecases.run import RunCodexUseCase
from devkit_dispatch.features.codex.usecases.status import ListRunsUseCase

DISTRIBUTION = "devkit-dispatch"
SANDBOX_HELP = f"Codex sandbox: {' or '.join(ALLOWED_SANDBOXES)} (no bypass value is accepted)"
MODEL_HELP = "Codex model slug, or a family alias (astra, luna, terra, sol, any case, optional -latest)"
ADD_DIR_HELP = "Extra writable root for a workspace-write run, passed to Codex as --add-dir (repeatable)"


@click.group(name="codex")
@version_option(DISTRIBUTION)
def cli() -> None:
    """Run, resume, inspect and fingerprint headless Codex CLI runs."""


def _prompt(value: str | None) -> str:
    if value is not None:
        return value
    if sys.stdin is None or sys.stdin.isatty():
        raise ArgumentError(
            "no prompt: --prompt was omitted and standard input is a terminal",
            target_files=["--prompt"],
            fix="Pass the prompt with --prompt or pipe it on standard input",
        )
    # Read bytes as UTF-8 whatever the locale, as Codex reads its prompt.
    buffer = getattr(sys.stdin, "buffer", None)
    return buffer.read().decode("utf-8", errors="replace") if buffer is not None else sys.stdin.read()


def _echo_result(result: RunResult, output_format: str) -> None:
    if is_json(output_format):
        echo_json(result.to_dict())
    else:
        click.echo(
            sentinel(
                "CODEX_RUN",
                result.session_id,
                exit_code=result.exit_code,
                sandbox=result.sandbox,
                model=result.model,
                effort=result.effort,
                workspace=str(result.workspace),
                fingerprint=result.workspace_fingerprint,
                error_events=len(result.error_events),
                timed_out=result.timed_out,
                saved_log=str(result.saved_log) if result.saved_log is not None else None,
            )
        )
        for event in result.error_events:
            click.echo(sentinel("CODEX_ERROR_EVENT", event))
        if result.error is not None:
            for line in result.stderr:
                click.echo(sentinel("CODEX_STDERR", line))
        message = result.final_message
        click.echo(sentinel("CODEX_FINAL_MESSAGE", None, lines=len(message.splitlines())))
        if message:
            click.echo(message)
    if result.error is not None:
        raise Reported(result.error)


def _run_options[F: Callable[..., Any]](fn: F) -> F:
    for option in reversed(
        (
            click.option("--cd", "workdir", required=True, help="Workspace directory"),
            click.option("--sandbox", default="workspace-write", show_default=True, help=SANDBOX_HELP),
            click.option("--model", required=True, help=MODEL_HELP),
            click.option("--effort", required=True, help="Reasoning effort, one lower-case word (high, medium, ...)"),
            click.option("--add-dir", "add_dirs", multiple=True, help=ADD_DIR_HELP),
            click.option("--timeout", default=None, help="Stop the run after this duration (600s, 30m, 1h)"),
            click.option(
                "--save-log",
                default=None,
                type=click.Path(path_type=Path),
                help="Also write the raw, unredacted event stream to this file (mode 0600)",
            ),
            click.option("--prompt", "prompt", default=None, help="Prompt text [default: read standard input]"),
        )
    ):
        fn = option(fn)
    return fn


@cli.command(name="run")
@_run_options
@click.option("--worktree", is_flag=True, help="Let Codex run in its own managed Git worktree (no workspace lock)")
@FORMAT_OPTION
@boundary
def run_cmd(
    workdir: str,
    sandbox: str,
    model: str,
    effort: str,
    add_dirs: tuple[str, ...],
    timeout: str | None,
    save_log: Path | None,
    prompt: str | None,
    worktree: bool,
    output_format: str,
) -> None:
    """Start a headless Codex session in --cd and print its session ID, fingerprint and final message."""
    request = RunRequest(
        prompt=_prompt(prompt),
        workdir=workdir,
        sandbox=sandbox,
        model=model,
        effort=effort,
        worktree=worktree,
        timeout=timeout,
        save_log=save_log,
        add_dirs=add_dirs,
    )
    _echo_result(RunCodexUseCase().execute(request), output_format)


@cli.command(name="resume")
@click.argument("session_id")
@_run_options
@FORMAT_OPTION
@boundary
def resume_cmd(
    session_id: str,
    workdir: str,
    sandbox: str,
    model: str,
    effort: str,
    add_dirs: tuple[str, ...],
    timeout: str | None,
    save_log: Path | None,
    prompt: str | None,
    output_format: str,
) -> None:
    """Continue the recorded Codex session SESSION_ID with a follow-up prompt."""
    request = RunRequest(
        prompt=_prompt(prompt),
        workdir=workdir,
        sandbox=sandbox,
        model=model,
        effort=effort,
        session_id=session_id,
        timeout=timeout,
        save_log=save_log,
        add_dirs=add_dirs,
    )
    _echo_result(RunCodexUseCase().execute(request), output_format)


def _counts(counts: dict[str, int]) -> str:
    return ",".join(f"{kind}:{count}" for kind, count in sorted(counts.items()))


@cli.command(name="status")
@click.option("--cd", "workdir", default=None, help="List only this workspace's runs")
@FORMAT_OPTION
@boundary
def status_cmd(workdir: str | None, output_format: str) -> None:
    """List the live Codex runs of the current user, without prompt, command or message text."""
    runs = ListRunsUseCase().execute(workdir)
    if is_json(output_format):
        echo_json({"runs": [run.to_dict() for run in runs]})
        return
    for run in runs:
        click.echo(
            sentinel(
                "CODEX_STATUS",
                run.pid,
                session_id=run.session_id,
                sandbox=run.sandbox,
                model=run.model,
                effort=run.effort,
                workspace=run.workspace,
                started_at=run.started_at,
                updated_at=run.updated_at,
                events=_counts(run.event_counts),
                last_event=run.last_event,
                last_item=run.last_item,
                last_item_outcome=run.last_item_outcome,
            )
        )
    if not runs:
        click.echo("[OK: no live Codex runs]")


@cli.command(name="fingerprint")
@click.option("--cd", "workdir", required=True, help="Workspace directory")
@FORMAT_OPTION
@boundary
def fingerprint_cmd(workdir: str, output_format: str) -> None:
    """Print the digest of HEAD, the index and the working tree of --cd (not-git outside Git)."""
    resolved, digest = FingerprintUseCase().execute(workdir)
    if is_json(output_format):
        echo_json({"workspace": str(resolved), "fingerprint": digest})
    else:
        click.echo(sentinel("CODEX_FINGERPRINT", digest, workspace=str(resolved)))
