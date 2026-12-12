"""Coordinate private dispatch sessions and publish ordered attempt results."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from threading import Event
from time import monotonic
from typing import Any
from uuid import uuid4

from devkit_core.base.usecase import BaseUseCase

from devkit_dispatch.features.dispatch.models import Failure, Job, Launch, Request, Result
from devkit_dispatch.features.dispatch.repositories import artifacts, config, process, state


def _outcome(result: Result, reason: str, expect: str | None) -> str:
    if reason == "cancelled":
        return "DISPATCH_STOPPED"
    if reason != "end_turn":
        return "DISPATCH_TRANSPORT"
    if any("reason" in item for item in result.artifacts):
        return "DISPATCH_ARTIFACT"
    if expect and not any(item["kind"] == expect for item in result.artifacts):
        return "DISPATCH_MISSING"
    if not result.text.strip() and not result.artifacts:
        return "DISPATCH_EMPTY"
    return "DISPATCH_OK"


@dataclass
class _Attempt:
    store: state.Store
    session: state.Session
    job: Job
    result: Result
    launch: Launch | None
    setup_seconds: float

    def _turn(self, launch: Launch, timeout: int, interrupted: Event) -> str:
        deadline = monotonic() + timeout - self.setup_seconds
        result = self.result
        directory = self.store.directory(result.attempt_id)
        output = directory / "output"

        def stopping() -> bool:
            return interrupted.is_set() or self.store.stopping(result.attempt_id)

        if stopping():
            raise Failure("DISPATCH_STOPPED")
        payload: dict[str, object] = {
            "runtime": launch.runtime,
            "agent": self.job.agent,
            "argv": launch.argv,
            "cwd": str(self.session.cwd),
            "attempt_id": result.attempt_id,
            "backend": self.session.backend,
            "model": self.job.model,
            "prompt": self.job.prompt,
            "images": list(self.job.images),
            "timeout": timeout,
        }

        def check_budget() -> None:
            if monotonic() >= deadline:
                raise Failure("DISPATCH_TIMEOUT")
            if stopping():
                raise Failure("DISPATCH_STOPPED")

        with artifacts.Collector(output, directory / "evidence", check_budget) as collector:

            def receive(event: dict[str, object]) -> None:
                match event["type"]:
                    case "ready":
                        self.session.submit(str(event["backend"]))
                        return
                    case "unsent":
                        self.session.resolve()
                        return
                    case "text":
                        chunk = str(event["text"])
                        try:
                            chunk.encode("utf-8")
                        except UnicodeEncodeError:
                            raise Failure("DISPATCH_TRANSPORT") from None
                        result.text += chunk
                    case "artifact":
                        result.artifacts.append(collector.collect(event))
                    case "done":
                        self.session.resolve()
                        if event["stopReason"] == "cancelled":
                            result.cancellation = "confirmed"
                result.partial = bool(result.text or result.artifacts)
                self.store.save(result)

            return process.execute(launch, self.session.cwd, output, payload, deadline, stopping, receive)

    def run(self, timeout: int, interrupted: Event) -> None:
        try:
            if self.launch is None:
                raise Failure("DISPATCH_SETUP")
            reason = self._turn(self.launch, timeout, interrupted)
            code = _outcome(self.result, reason, self.job.expect)
        except Failure as failure:
            code = failure.code
        except OSError:
            code = "DISPATCH_ARTIFACT"
        if code == "DISPATCH_STOPPED" and interrupted.is_set():
            code = "DISPATCH_INTERRUPTED"
        self.finish(code)

    def finish(self, code: str) -> None:
        self.result.state = {
            "DISPATCH_OK": "succeeded",
            "DISPATCH_STOPPED": "stopped",
            "DISPATCH_INTERRUPTED": "interrupted",
        }.get(code, "failed")
        self.result.code = code
        if code == "DISPATCH_OK":
            self.result.partial = False
        self.store.save(self.result)


def _collect(attempts: list[_Attempt], request: Request) -> None:
    interrupted = Event()
    with ThreadPoolExecutor(max_workers=request.jobs) as pool:
        try:
            futures = [pool.submit(attempt.run, request.timeout, interrupted) for attempt in attempts]
            for future in futures:
                future.result()
        except KeyboardInterrupt:
            # Signal the owners before executor shutdown waits for their bounded cancellation.
            interrupted.set()
    if interrupted.is_set():
        for attempt in attempts:
            if attempt.result.state == "running":  # Interrupted during submission.
                attempt.finish("DISPATCH_INTERRUPTED")


class Dispatch(BaseUseCase):
    """Inspect local records or run one bounded batch under exclusive session locks."""

    def execute(self, request: Request) -> dict[str, Any]:
        try:
            return _dispatch(request, state.Store())
        except OSError:
            raise Failure("DISPATCH_SETUP") from None


def _dispatch(request: Request, store: state.Store) -> dict[str, Any]:
    if request.operation == "status":
        return store.status(request.identity, request.recent)
    if request.operation == "stop":
        if not request.identity:
            raise Failure("DISPATCH_INPUT")
        return store.stop(request.identity)

    settings = config.Config()
    with ExitStack() as locks:
        reserved = None
        if request.operation == "resume":
            if not request.identity:
                raise Failure("DISPATCH_INPUT")
            reserved = locks.enter_context(store.session(request.identity))
        jobs = settings.jobs(request, reserved.previous if reserved else None)
        attempts = []
        for index, job in enumerate(jobs):
            started = monotonic()
            session = reserved or locks.enter_context(store.session(None))
            result = Result(index, job.target, job.model, uuid4().hex, session.id)
            try:
                launch = settings.launch(job.agent)
            except Failure as failure:
                if failure.code != "DISPATCH_SETUP":
                    raise
                launch = None
            else:
                # Binding changes refuse the command before any run or prompt exists.
                session.bind(job, launch)
            attempts.append(_Attempt(store, session, job, result, launch, monotonic() - started))

        results = [attempt.result for attempt in attempts]
        with store.run(results) as run_id:
            _collect(attempts, request)
            return {"run_id": run_id, "results": [asdict(result) for result in results]}
