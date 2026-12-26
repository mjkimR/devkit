"""The checker scripts (`scripts/fetch_tlc.py`, `scripts/models_check.sh`) in a temporary workspace.

The download is a stand-in passed to the script and the model command is a stand-in `uv` on PATH: no test uses the
network, Java or the real checker.
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import os
import shutil
import subprocess
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[4]
FETCH = ROOT / "scripts/fetch_tlc.py"
MODELS = ROOT / "scripts/models_check.sh"
JAR = b"the pinned checker"
DIGEST = hashlib.sha256(JAR).hexdigest()
URL = "https://github.com/tlaplus/tlaplus/releases/download/v1.2.3/tla2tools.jar"


def load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("fetch_tlc_script", FETCH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Remote:
    """Stands in for `urllib.request.urlopen` and records each call."""

    def __init__(self, body: io.BytesIO) -> None:
        self.body = body
        self.calls: list[tuple[str, float]] = []

    def __call__(self, url: str, *, timeout: float) -> io.BytesIO:
        self.calls.append((url, timeout))
        return self.body


class Interrupted(io.BytesIO):
    """Delivers a first block, then loses the connection."""

    def read(self, size: int | None = -1, /) -> bytes:
        if self.tell():
            raise ConnectionResetError("connection lost")
        return super().read(4)


def pin(root: Path, path: str = "cache/tlc.jar", **fields: Any) -> Path:
    values = {"path": path, "version": "1.2.3", "sha256": DIGEST} | fields
    config = root / ".devkit/config.toml"
    config.parent.mkdir(exist_ok=True)
    config.write_text("[tool.docs.models]\n" + "".join(f'{key} = "{value}"\n' for key, value in values.items()))
    return root / path


def files(directory: Path) -> list[str]:
    return sorted(path.name for path in directory.iterdir())


def test_present_and_right_uses_no_network(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = pin(tmp_path)
    target.parent.mkdir()
    target.write_bytes(JAR)
    remote = Remote(io.BytesIO(JAR))

    load_script().main(tmp_path, remote)

    assert remote.calls == []
    assert capsys.readouterr().out.startswith("[OK: TLC 1.2.3 ")


def test_missing_is_fetched_from_the_pinned_release(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = pin(tmp_path)
    remote = Remote(io.BytesIO(JAR))

    load_script().main(tmp_path, remote)

    assert [url for url, _ in remote.calls] == [URL]
    assert remote.calls[0][1] > 0
    assert target.read_bytes() == JAR
    assert files(target.parent) == ["tlc.jar"]
    assert capsys.readouterr().out.startswith("[FETCHED: TLC 1.2.3 ")


def test_home_path_expands(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = tmp_path / "home"
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    monkeypatch.setenv("HOME", str(home))
    pin(workspace, "~/.cache/devkit/tlc.jar")

    load_script().main(workspace, Remote(io.BytesIO(JAR)))

    assert (home / ".cache/devkit/tlc.jar").read_bytes() == JAR


def test_present_and_wrong_is_reported_and_replaced(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = pin(tmp_path)
    target.parent.mkdir()
    target.write_bytes(b"replaced by someone")

    load_script().main(tmp_path, Remote(io.BytesIO(JAR)))

    assert target.read_bytes() == JAR
    assert f"expected {DIGEST}" in capsys.readouterr().err


@pytest.mark.parametrize("present", [None, b"an older file"])
@pytest.mark.parametrize(
    ("body", "message"),
    [
        pytest.param(io.BytesIO, "SHA-256", id="mismatch"),
        pytest.param(Interrupted, "connection lost", id="interrupted"),
    ],
)
def test_failed_download_leaves_the_target(
    tmp_path: Path, body: type[io.BytesIO], message: str, present: bytes | None
) -> None:
    target = pin(tmp_path)
    target.parent.mkdir()
    if present is not None:
        target.write_bytes(present)

    with pytest.raises(SystemExit, match=message):
        load_script().main(tmp_path, Remote(body(b"something else")))

    assert files(target.parent) == ([] if present is None else ["tlc.jar"])
    if present is not None:
        assert target.read_bytes() == present


def test_oversized_download_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = pin(tmp_path)
    script = load_script()
    monkeypatch.setattr(script, "MAX_BYTES", len(JAR) - 1)

    with pytest.raises(SystemExit, match="larger than"):
        script.main(tmp_path, Remote(io.BytesIO(JAR)))

    assert files(target.parent) == []


@pytest.mark.parametrize("text", [None, "", "[tool.docs]\n"])
def test_missing_pin_is_an_error(tmp_path: Path, text: str | None) -> None:
    if text is not None:
        (tmp_path / ".devkit").mkdir()
        (tmp_path / ".devkit/config.toml").write_text(text)
    remote = Remote(io.BytesIO(JAR))

    with pytest.raises(SystemExit) as error:
        load_script().main(tmp_path, remote)

    # A string code prints to stderr and exits 1.
    assert isinstance(error.value.code, str) and ".devkit/config.toml" in error.value.code
    assert remote.calls == []


@pytest.mark.parametrize("fields", [{"sha256": "abc"}, {"version": "../1"}, {"path": ""}])
def test_malformed_pin_is_an_error(tmp_path: Path, fields: dict[str, str]) -> None:
    pin(tmp_path, **fields)

    with pytest.raises(SystemExit, match=f"{next(iter(fields))} is missing or malformed"):
        load_script().main(tmp_path, Remote(io.BytesIO(JAR)))


def models_workspace(root: Path, *models: str) -> Path:
    """A workspace with the script, the given model directories and a `uv` that logs calls and fails for *-bad."""
    (root / "scripts").mkdir()
    shutil.copy(MODELS, root / "scripts")
    for model in models:
        (root / model / "model").mkdir(parents=True)
    uv = root / "bin/uv"
    uv.parent.mkdir()
    uv.write_text('#!/bin/sh\necho "$*" >> calls\ncase "$*" in *-bad) exit 1 ;; esac\n')
    uv.chmod(0o755)
    return root


def check_models(root: Path) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    result = subprocess.run(
        ["bash", str(root / "scripts/models_check.sh")],
        env={"PATH": f"{root / 'bin'}{os.pathsep}{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        timeout=60,
    )
    calls = root / "calls"
    return result, calls.read_text().splitlines() if calls.exists() else []


def test_every_model_runs(tmp_path: Path) -> None:
    root = models_workspace(
        tmp_path, "docs/direction/invariants/area/INV-one", "docs/packages/pkg/direction/invariants/area/INV-two"
    )
    (root / "docs/direction/invariants/area/INV-without-model").mkdir()

    result, calls = check_models(root)

    assert result.returncode == 0, result.stderr
    assert calls == [f"run --no-active devkit docs model check {name}" for name in ("INV-one", "INV-two")]


def test_a_failed_model_fails_after_the_others_ran(tmp_path: Path) -> None:
    root = models_workspace(
        tmp_path, "docs/direction/invariants/area/INV-a-bad", "docs/direction/invariants/area/INV-b"
    )

    result, calls = check_models(root)

    assert result.returncode == 1
    assert "1 of 2 models failed: INV-a-bad" in result.stderr
    assert len(calls) == 2


def test_no_model_is_an_error(tmp_path: Path) -> None:
    result, calls = check_models(models_workspace(tmp_path))

    assert result.returncode == 1
    assert "no model found" in result.stderr
    assert calls == []
