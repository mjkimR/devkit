"""Worker CLI test helpers."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from devkit_spec.features.worker.cli import commands
from devkit_spec.features.worker.usecases.inspect import InspectWorkerUseCase

Runner = Callable[[Path, Any], dict]


def patch_inspect_runner(monkeypatch: pytest.MonkeyPatch, runner: Runner) -> None:
    """Make `devkit-spec worker inspect` run the real use case with `runner` in place of the wrapped checks."""
    use_case = InspectWorkerUseCase()
    monkeypatch.setattr(
        commands,
        "InspectWorkerUseCase",
        lambda: SimpleNamespace(execute=lambda root, **kwargs: use_case.execute(root, **kwargs, runner=runner)),
    )
