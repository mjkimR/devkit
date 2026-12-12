"""Dispatch configuration, input capture and installed launcher selection (AC-01, AC-02, AC-05)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from devkit_dispatch.features.dispatch.models import Failure, Job, Request
from devkit_dispatch.features.dispatch.repositories import config
from devkit_dispatch.features.dispatch.repositories.config import Config


@pytest.fixture
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("HOME", str(tmp_path))
    path = tmp_path / ".config/devkit/dispatch.toml"
    path.parent.mkdir(parents=True)
    return path


def _binary(path: Path) -> None:
    path.write_text("#!/bin/sh\nexit 1\n")
    path.chmod(0o755)


@pytest.fixture
def install(settings: Path, tmp_path: Path) -> Path:
    package = tmp_path / "acpx"
    (package / "dist").mkdir(parents=True)
    (package / "dist/runtime.js").touch()
    _binary(package / "dist/cli.js")
    manifest = {
        "name": "acpx",
        "version": "0.24.0",
        "bin": {"acpx": "dist/cli.js"},
        "exports": {"./runtime": {"import": "./dist/runtime.js"}},
    }
    (package / "package.json").write_text(json.dumps(manifest))
    binaries = tmp_path / "trusted bin"
    binaries.mkdir()
    (binaries / "acpx").symlink_to(package / "dist/cli.js")
    for name in ("node", "pi-acp", "pi", "codex-acp", "codex", "agy", "claude-agent-acp"):
        _binary(tmp_path / name)
        (binaries / name).symlink_to(tmp_path / name)
    settings.write_text(f'bin_dirs = ["{binaries}"]')
    return binaries


@pytest.mark.parametrize(
    ("agent", "argv", "child"),
    [
        ("pi", ["pi-acp"], {"PI_ACP_PI_COMMAND": "pi"}),
        ("codex", ["codex-acp"], {"CODEX_PATH": "codex"}),
        ("antigravity", ["agy", "acp"], {}),
        ("claude", ["claude-agent-acp"], {}),
    ],
)
def test_trusted_launch(
    install: Path, monkeypatch: pytest.MonkeyPatch, agent: str, argv: list[str], child: dict[str, str]
) -> None:
    home = install.parent
    project = home / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    for name in ("node", "acpx", *argv, *child.values()):
        _binary(project / name)
    for key in ("PATH", "NODE_OPTIONS", "NODE_PATH", "CODEX_PATH", "PI_ACP_PI_COMMAND", "ACPX_AUTH_PI_ACP_PI_COMMAND"):
        monkeypatch.setenv(key, str(project))
    launch = Config().launch(agent)
    assert launch.node == str(home / "node")
    assert launch.runtime == str(home / "acpx/dist/runtime.js")
    assert launch.argv == [str(home / argv[0]), *argv[1:]]
    assert launch.env == {
        "PATH": str(install),
        "HOME": str(home),
        "PI_SKIP_VERSION_CHECK": "1",
        **{key: str(home / value) for key, value in child.items()},
    }


@pytest.mark.parametrize("name", ["pi", "pi-acp", "acpx", "node"])
def test_no_fallback_to_path(install: Path, name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", str(install.parent))
    (install / name).unlink()
    with pytest.raises(Failure, match="DISPATCH_SETUP"):
        Config().launch("pi")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("version", "0.24.1"),
        ("name", "other"),
        ("bin", {"acpx": "other.js"}),
        ("exports", {"./runtime": "./../pi"}),
        ("exports", {"./runtime": "./missing"}),
        ("exports", {}),
    ],
)
def test_verify_acpx_package(install: Path, field: str, value: object) -> None:
    manifest = install.parent / "acpx/package.json"
    data = json.loads(manifest.read_text())
    data[field] = value
    manifest.write_text(json.dumps(data))
    with pytest.raises(Failure, match="DISPATCH_SETUP"):
        Config().launch("pi")


def test_require_npm_link(install: Path) -> None:
    (install / "acpx").unlink()
    _binary(install / "acpx")
    with pytest.raises(Failure, match="DISPATCH_SETUP"):
        Config().launch("pi")


@pytest.mark.parametrize("name", [".", "/tmp:.", ""])
def test_invalid_search_path(settings: Path, name: str) -> None:
    settings.write_text(f'bin_dirs = ["{name}"]')
    with pytest.raises(Failure, match="DISPATCH_SETUP"):
        Config().launch("pi")


def test_missing_configuration(settings: Path) -> None:
    reader = Config()
    assert reader.jobs(Request("run", ("pi",), prompt="go")) == [Job("pi", "pi", None, "go", (), None)]
    with pytest.raises(Failure, match="DISPATCH_SETUP"):
        reader.launch("pi")


def test_relative_home_never_selects_project_config(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", ".")
    with pytest.raises(Failure, match="DISPATCH_SETUP"):
        Config()


def test_compare_reuses_ordered_capture(settings: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings.write_text(
        '[profiles.visual]\nagent="pi"\nmodel="fast"\n[presets.review]\nagents=["@visual","codex","@visual"]'
    )
    reader = Config()
    settings.unlink()
    reads: list[str] = []

    def capture(path: str) -> str:
        reads.append(path)
        return path

    monkeypatch.setattr(config.artifacts, "read_image", capture)
    request = Request("compare", preset="review", image=("abcd", "efgh"), prompt=" same ", expect="image")
    jobs = reader.jobs(request)
    assert reads == ["abcd", "efgh"]
    assert jobs == [
        Job("@visual", "pi", "fast", " same ", request.image, "image"),
        Job("codex", "codex", None, " same ", request.image, "image"),
        Job("@visual", "pi", "fast", " same ", request.image, "image"),
    ]


def test_resume_uses_saved_binding_with_new_inputs(settings: Path) -> None:
    settings.write_text('[profiles.old]\nagent="codex"')
    previous = Job("@old", "pi", "exact", "old", ("old",), "file")
    assert Config().jobs(Request("resume", prompt="new"), previous) == [Job("@old", "pi", "exact", "new", (), None)]


@pytest.mark.parametrize(
    "request_data",
    [
        Request("compare", ("pi",), preset="review"),
        Request("compare", preset="review"),
        Request("compare", preset="missing"),
        Request("compare", ("pi",) * 33),
        Request("compare"),
        Request("run", ("@visual",), model="other"),
        Request("run", ("@missing",)),
        Request("run", ("unknown",)),
        Request("run", ("pi",), jobs=9),
        Request("run", ("pi",), jobs=0),
        Request("run", ("pi",), timeout=0),
        Request("run", ("pi",), timeout=3601),
        Request("run", ("pi",), image=("https://example.com",)),
    ],
)
def test_refuse_invalid_inputs(settings: Path, request_data: Request) -> None:
    settings.write_text(
        '[profiles.visual]\nagent="pi"\nmodel="fast"\n[presets.review]\nagents=["other"]\n'
        '[presets.other]\nagents=["pi"]'
    )
    with pytest.raises(Failure, match="DISPATCH_INPUT"):
        Config().jobs(replace(request_data, prompt="check"))


def test_parallel(settings: Path, tmp_path: Path) -> None:
    settings.write_text('[profiles.visual]\nagent="pi"')
    path = tmp_path / "jobs.json"
    path.write_text(
        '[{"target":"codex","prompt":"one","expect":"file"},{"target":"@visual","model":"m","prompt":"two"}]'
    )
    assert Config().jobs(Request("parallel", file=str(path), jobs=8, timeout=3600)) == [
        Job("codex", "codex", None, "one", (), "file"),
        Job("@visual", "pi", "m", "two", (), None),
    ]


@pytest.mark.parametrize(
    "invalid",
    [
        {"command": "other"},
        {"target": []},
        {"prompt": " "},
        {"prompt": "\ud800"},
        {"images": "a.png"},
        {"images": [1]},
        {"model": 12},
        {"expect": "pdf"},
        {"expect": None},
    ],
)
def test_reject_invalid_peer(settings: Path, invalid: dict[str, object]) -> None:
    path = settings.parent / "jobs.json"
    row = {"target": "pi", "prompt": "one"}
    path.write_text(json.dumps([row, {**row, **invalid}]))
    with pytest.raises(Failure, match="DISPATCH_INPUT"):
        Config().jobs(Request("parallel", file=str(path)))


def test_aggregate_image_limit_across_jobs(settings: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = settings.parent / "jobs.json"
    path.write_text(json.dumps([{"target": "pi", "prompt": "one", "images": ["x"]}] * 2))
    monkeypatch.setattr(config.artifacts, "read_image", lambda _: "YWJj" * 20)
    monkeypatch.setattr(config, "_INPUT_LIMIT", 119)
    with pytest.raises(Failure, match="DISPATCH_INPUT"):
        Config().jobs(Request("parallel", file=str(path)))
