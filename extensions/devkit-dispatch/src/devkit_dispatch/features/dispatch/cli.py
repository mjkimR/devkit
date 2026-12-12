"""Click boundary for independent foreground dispatch and local inspection."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import click
from devkit.advisory import Actor, AdvisoryError, ArgumentError, ExitCode, Retry
from devkit_dist.adapters.cli import (
    FORMAT_OPTION,
    boundary,
    echo_json,
    exit_on_problems,
    is_json,
    sentinel,
    version_option,
)

from devkit_dispatch.features.dispatch.models import Failure, Request
from devkit_dispatch.features.dispatch.usecases import Dispatch

_MESSAGES = {
    "DISPATCH_INPUT": "Invalid dispatch input. Check selectors, job fields, local PNGs and dispatch.toml.",
    "DISPATCH_UNKNOWN": "Unknown local ID. Select a run, attempt or session ID from recent status.",
    "DISPATCH_BUSY": "The session has an active or unresolved attempt. Check local status and upstream activity.",
    "DISPATCH_SETUP": "Check private state access and bin_dirs in ~/.config/devkit/dispatch.toml for Node, acpx "
    "0.24.0, the adapter and its agent CLI.",
    "DISPATCH_MODEL": "The agent could not select the requested model. Check the agent's supported models.",
    "DISPATCH_SESSION": "Cannot attach safely. Check the recorded session, launcher, model and working directory.",
    "DISPATCH_TRANSPORT": "The agent connection failed. Check the adapter and agent login.",
    "DISPATCH_TIMEOUT": "The attempt timed out. Check partial results and upstream activity before any new work.",
    "DISPATCH_STOPPED": "The attempt stopped. Check cancellation and partial results.",
    "DISPATCH_INTERRUPTED": "The attempt lost its owner. Check the agent for outstanding work.",
    "DISPATCH_EMPTY": "The turn returned no answer or verified artifact. Check the agent's output capabilities.",
    "DISPATCH_ARTIFACT": "Artifact validation failed. Inspect the rejection reason and output format.",
    "DISPATCH_MISSING": "The requested artifact is absent. Check that the agent can return the required kind.",
}


def _problem(code: str, operation: str, attempts: list[str] | None = None) -> AdvisoryError:
    message = _MESSAGES[code]
    if not attempts and code in {"DISPATCH_INPUT", "DISPATCH_UNKNOWN"}:
        command = "status --recent" if code == "DISPATCH_UNKNOWN" else f"{operation} --help"
        return ArgumentError(message, code=code, fix=f"uv run devkit dispatch {command}")

    # A failed turn may have had effects. Never authorize automatic resubmission.
    setup = code in {"DISPATCH_SETUP", "DISPATCH_MODEL"}
    details = [f"Attempts: {', '.join(attempts)}"] if attempts else []
    return AdvisoryError(
        message,
        *details,
        code=code,
        exit_code=ExitCode.FINDINGS if attempts else ExitCode.ERROR,
        actor=Actor.USER if setup else Actor.NONE,
        retry=Retry.AFTER_FIX if setup else Retry.UNSAFE,
        fix="uv run devkit dispatch status --recent",
    )


def _echo_run(run: dict[str, Any]) -> None:
    click.echo(sentinel("DISPATCH_RUN", run["run_id"], attempts=len(run["results"])))
    fields = ("session_id", "state", "index", "target", "model", "code", "partial", "cancellation", "path")
    for result in run["results"]:
        attempt = result["attempt_id"]
        facts = {key: result[key] for key in fields if key in result}
        click.echo(sentinel("DISPATCH_ATTEMPT", attempt, **facts))
        for artifact in result.get("artifacts", []):
            click.echo(sentinel("DISPATCH_ARTIFACT", attempt, **artifact))


def _execute(request: Request, output_format: str) -> None:
    try:
        report = Dispatch().execute(request)
    except Failure as exc:
        raise _problem(exc.code, request.operation) from exc
    except OSError:
        raise _problem("DISPATCH_SETUP", request.operation) from None

    # Saved outcomes are inspection data, not new failures of the status command.
    failures: dict[str, list[str]] = {}
    if request.operation not in {"status", "stop"}:
        for result in report["results"]:
            if result["state"] != "succeeded":
                failures.setdefault(result["code"], []).append(result["attempt_id"])
    problems = [_problem(code, request.operation, attempts) for code, attempts in failures.items()]
    if is_json(output_format):
        echo_json({**report, "errors": [problem.to_dict() for problem in problems], "notices": []})
    elif "runs" in report:
        for run in report["runs"]:
            _echo_run(run)
        if not report["runs"]:
            click.echo("[OK: no matching dispatch runs]")
    elif request.operation == "stop":
        click.echo(sentinel("DISPATCH_STOP", report["attempt_id"], state=report["state"]))
    else:
        _echo_run(report)
    exit_on_problems(problems)


def _number(value: str, flag: str, upper: int) -> int:
    try:
        number = int(value)
    except ValueError:
        number = 0
    if not 1 <= number <= upper:
        raise ArgumentError(f"{flag} must be an integer from 1 to {upper}", code="DISPATCH_INPUT", target_files=[flag])
    return number


_timeout = click.option("--timeout", default="300", show_default=True, help="Seconds per attempt (1-3600)")
_jobs = click.option("--jobs", default="3", show_default=True, help="Maximum concurrent attempts (1-8)")


def _turn[F: Callable[..., Any]](fn: F) -> F:
    fn = _timeout(fn)
    fn = click.option("--expect", metavar="image|file", help="Require a verified artifact")(fn)
    fn = click.option("--image", multiple=True, help="Local PNG to attach in order (repeatable)")(fn)
    return click.option("--prompt", required=True, help="Text to send for this turn")(fn)


@click.group(name="dispatch")
@version_option("devkit-dispatch")
def cli() -> None:
    """Run installed agents through acpx and inspect their local records."""


@cli.command()
@click.option("--target", multiple=True, required=True, help="One agent or @profile")
@click.option("--model", multiple=True, help="Requested model ID")
@_turn
@FORMAT_OPTION
@boundary
def run(target: tuple[str, ...], model: tuple[str, ...], timeout: str, output_format: str, **turn: Any) -> None:
    """Run one assignment."""
    if len(set(model)) > 1:
        raise ArgumentError("Choose one model", code="DISPATCH_INPUT", target_files=["--model"])
    request = Request(
        "run", target=target, model=model[0] if model else None, timeout=_number(timeout, "--timeout", 3600), **turn
    )
    _execute(request, output_format)


@cli.command()
@click.option("--target", multiple=True, help="Agent or @profile in comparison order (repeatable)")
@click.option("--preset", help="Ordered preset instead of --target")
@_turn
@_jobs
@FORMAT_OPTION
@boundary
def compare(jobs: str, timeout: str, output_format: str, **turn: Any) -> None:
    """Send the same text and images to multiple reviewers."""
    request = Request("compare", jobs=_number(jobs, "--jobs", 8), timeout=_number(timeout, "--timeout", 3600), **turn)
    _execute(request, output_format)


@cli.command()
@click.option("--file", required=True, help="JSON array of assignments")
@_jobs
@_timeout
@FORMAT_OPTION
@boundary
def parallel(file: str, jobs: str, timeout: str, output_format: str) -> None:
    """Run independent assignments in input order."""
    request = Request(
        "parallel", file=file, jobs=_number(jobs, "--jobs", 8), timeout=_number(timeout, "--timeout", 3600)
    )
    _execute(request, output_format)


@cli.command()
@click.argument("session")
@_turn
@FORMAT_OPTION
@boundary
def resume(session: str, timeout: str, output_format: str, **turn: Any) -> None:
    """Send a new turn to the recorded SESSION."""
    request = Request("resume", identity=session, timeout=_number(timeout, "--timeout", 3600), **turn)
    _execute(request, output_format)


@cli.command()
@click.argument("run", required=False)
@click.option("--recent", is_flag=True, help="List the 20 most recent runs")
@FORMAT_OPTION
@boundary
def status(run: str | None, recent: bool, output_format: str) -> None:
    """List active attempts or inspect the saved results of RUN."""
    if run is not None and recent:
        raise ArgumentError("Choose RUN or --recent", code="DISPATCH_INPUT", target_files=["--recent"])
    _execute(Request("status", identity=run, recent=recent), output_format)


@cli.command()
@click.argument("attempt")
@FORMAT_OPTION
@boundary
def stop(attempt: str, output_format: str) -> None:
    """Request cancellation from the owner of ATTEMPT."""
    _execute(Request("stop", identity=attempt), output_format)
