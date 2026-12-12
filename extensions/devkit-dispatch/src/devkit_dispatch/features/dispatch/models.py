"""Shared contracts for dispatch requests, launches and attempt records."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Failure(Exception):
    """A dispatch failure identified by its full DISPATCH_ code."""

    code: str

    def __post_init__(self) -> None:
        super().__init__(self.code)


@dataclass(frozen=True)
class Job:
    """One resolved assignment with captured PNGs encoded in base64."""

    target: str
    agent: str
    model: str | None
    prompt: str
    images: tuple[str, ...]
    expect: str | None


@dataclass(frozen=True)
class Launch:
    """Resolved runtime and adapter invocation for one assignment."""

    node: str
    runtime: str
    argv: list[str]
    env: dict[str, str]


@dataclass(frozen=True)
class Request:
    """Dispatch command options before resolving selectors and reading inputs."""

    operation: str
    target: tuple[str, ...] = ()
    preset: str | None = None
    model: str | None = None
    prompt: str = ""
    image: tuple[str, ...] = ()
    expect: str | None = None
    file: str | None = None
    identity: str | None = None
    recent: bool = False
    jobs: int = 3
    timeout: int = 300


@dataclass
class Result:
    """Evidence updated by the attempt owner as the turn progresses."""

    index: int
    target: str
    model: str | None
    attempt_id: str
    session_id: str
    state: str = "running"
    code: str = "DISPATCH_RUNNING"
    text: str = ""
    partial: bool = False
    cancellation: str = "unknown"
    artifacts: list[dict[str, object]] = field(default_factory=list)
    path: str = ""
