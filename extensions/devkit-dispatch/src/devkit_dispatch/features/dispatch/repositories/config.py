"""Resolve dispatch inputs and installed launchers from the user's configuration."""

from __future__ import annotations

import json
import os
import shutil
import tomllib
from pathlib import Path
from typing import Any

from devkit_dispatch.features.dispatch.models import Failure, Job, Launch, Request
from devkit_dispatch.features.dispatch.repositories import artifacts

_ADAPTERS = {
    "pi": ("pi-acp",),
    "codex": ("codex-acp",),
    "antigravity": ("agy", "acp"),
    "claude": ("claude-agent-acp",),
}
_INPUT_LIMIT = 32 * 1024 * 1024


def _text(value: object) -> str:
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise Failure("DISPATCH_INPUT")
    value.encode("utf-8")
    return value


def _table(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise Failure("DISPATCH_INPUT")
    return value


def _batch(value: object) -> list[Any]:
    if not isinstance(value, list) or not 1 <= len(value) <= 32:
        raise Failure("DISPATCH_INPUT")
    return value


def _runtime(binary: Path) -> str:
    """Verify the npm link and import only the installed acpx package's runtime."""
    cli = binary.resolve(strict=True)
    package = cli.parent.parent
    if not binary.is_symlink() or cli != package / "dist/cli.js":
        raise Failure("DISPATCH_SETUP")
    manifest = json.loads((package / "package.json").read_text(encoding="utf-8"))
    if (
        manifest["name"] != "acpx"
        or manifest["version"] != "0.24.0"
        or manifest["bin"]["acpx"] not in ("dist/cli.js", "./dist/cli.js")
    ):
        raise Failure("DISPATCH_SETUP")
    entry = manifest["exports"]["./runtime"]
    if isinstance(entry, dict):
        entry = entry.get("import", entry.get("default"))
    if not isinstance(entry, str) or not entry.startswith("./"):
        raise Failure("DISPATCH_SETUP")
    runtime = (package / entry).resolve(strict=True)
    if not runtime.is_relative_to(package) or not runtime.is_file():
        raise Failure("DISPATCH_SETUP")
    return str(runtime)


class Config:
    """Read one snapshot of the user settings for the entire submission."""

    def __init__(self) -> None:
        self._home = Path.home()
        if not self._home.is_absolute():
            raise Failure("DISPATCH_SETUP")
        path = self._home / ".config/devkit/dispatch.toml"
        try:
            with path.open("rb") as stream:
                settings = tomllib.load(stream)
        except FileNotFoundError:
            settings = {}
        except (OSError, ValueError, RecursionError):
            raise Failure("DISPATCH_INPUT") from None
        if settings.keys() - {"profiles", "presets", "bin_dirs"}:
            raise Failure("DISPATCH_INPUT")
        self._profiles = _table(settings.get("profiles", {}))
        self._presets = _table(settings.get("presets", {}))
        self._dirs = settings.get("bin_dirs", [])

    def launch(self, agent: str) -> Launch:
        """Resolve only the selected prerequisites, without running any executable."""
        try:
            if not isinstance(self._dirs, list) or not self._dirs:
                raise Failure("DISPATCH_SETUP")
            directories = []
            for name in self._dirs:
                if not isinstance(name, str) or not Path(name).is_absolute():
                    raise Failure("DISPATCH_SETUP")
                directory = str(Path(name).resolve())
                if os.pathsep in directory:
                    raise Failure("DISPATCH_SETUP")
                directories.append(directory)
            search = os.pathsep.join(directories)

            def installed(name: str) -> Path:
                match = shutil.which(name, path=search)
                if not match or not Path(match).is_file():
                    raise Failure("DISPATCH_SETUP")
                return Path(match)

            adapter, *args = _ADAPTERS[agent]
            env = {"HOME": str(self._home), "PATH": search, "PI_SKIP_VERSION_CHECK": "1"}
            if agent == "pi":
                env["PI_ACP_PI_COMMAND"] = str(installed("pi").resolve(strict=True))
            elif agent == "codex":
                env["CODEX_PATH"] = str(installed("codex").resolve(strict=True))
            return Launch(
                str(installed("node").resolve(strict=True)),
                _runtime(installed("acpx")),
                [str(installed(adapter).resolve(strict=True)), *args],
                env,
            )
        except (KeyError, OSError, RuntimeError, TypeError, ValueError):
            raise Failure("DISPATCH_SETUP") from None

    def _resolve(self, target: str, model: str | None) -> tuple[str, str | None]:
        agent = target
        if target.startswith("@"):
            profile = _table(self._profiles.get(_text(target[1:])))
            if profile.keys() - {"agent", "model"}:
                raise Failure("DISPATCH_INPUT")
            agent = _text(profile.get("agent"))
            if "model" in profile:
                configured = _text(profile["model"])
                if model is not None and model != configured:
                    raise Failure("DISPATCH_INPUT")
                model = configured
        if agent not in _ADAPTERS:
            raise Failure("DISPATCH_INPUT")
        return agent, model

    def _targets(self, request: Request) -> tuple[str, ...]:
        if request.preset is not None:
            if request.operation != "compare" or request.target:
                raise Failure("DISPATCH_INPUT")
            preset = _table(self._presets.get(_text(request.preset)))
            if preset.keys() != {"agents"}:
                raise Failure("DISPATCH_INPUT")
            return tuple(_text(item) for item in _batch(preset["agents"]))
        if request.operation == "run" and len(request.target) != 1:
            raise Failure("DISPATCH_INPUT")
        if request.operation not in ("run", "compare") or not 1 <= len(request.target) <= 32:
            raise Failure("DISPATCH_INPUT")
        return request.target

    def jobs(self, request: Request, previous: Job | None = None) -> list[Job]:
        """Capture compare inputs once and reject invalid batches before scheduling."""
        if not 1 <= request.jobs <= 8 or not 1 <= request.timeout <= 3600:
            raise Failure("DISPATCH_INPUT")
        try:
            if request.operation == "parallel":
                return self._parallel(Path(_text(request.file)))
            prompt = _text(request.prompt)
            images = _images(request.image)
            expect = _expect(request.expect) if request.expect is not None else None
            if request.operation == "resume":
                if previous is None or request.target or request.preset is not None or request.model is not None:
                    raise Failure("DISPATCH_INPUT")
                return [Job(previous.target, previous.agent, previous.model, prompt, images, expect)]
            model = _text(request.model) if request.model is not None else None
            return [
                Job(target, *self._resolve(_text(target), model), prompt, images, expect)
                for target in self._targets(request)
            ]
        except (OSError, ValueError, RecursionError):
            raise Failure("DISPATCH_INPUT") from None

    def _parallel(self, path: Path) -> list[Job]:
        if not path.is_file():
            raise Failure("DISPATCH_INPUT")
        with path.open("rb") as stream:
            data = stream.read(_INPUT_LIMIT + 1)
        if len(data) > _INPUT_LIMIT:
            raise Failure("DISPATCH_INPUT")
        rows = _batch(json.loads(data.decode("utf-8")))
        jobs = []
        remaining = _INPUT_LIMIT
        for item in rows:
            row = _table(item)
            if row.keys() - {"target", "model", "prompt", "images", "expect"}:
                raise Failure("DISPATCH_INPUT")
            target = _text(row.get("target"))
            model = _text(row["model"]) if "model" in row else None
            agent, model = self._resolve(target, model)
            paths = row.get("images", [])
            if not isinstance(paths, list):
                raise Failure("DISPATCH_INPUT")
            images = _images(paths, remaining)
            remaining -= sum(map(_size, images))
            expect = _expect(row["expect"]) if "expect" in row else None
            jobs.append(Job(target, agent, model, _text(row.get("prompt")), images, expect))
        return jobs


def _size(encoded: str) -> int:
    return len(encoded) // 4 * 3 - encoded.count("=", -2)


def _images(paths: list[str] | tuple[str, ...], remaining: int = _INPUT_LIMIT) -> tuple[str, ...]:
    images = []
    for path in paths:
        image = artifacts.read_image(_text(path))
        remaining -= _size(image)
        if remaining < 0:
            raise Failure("DISPATCH_INPUT")
        images.append(image)
    return tuple(images)


def _expect(value: object) -> str:
    if not isinstance(value, str) or value not in ("file", "image"):
        raise Failure("DISPATCH_INPUT")
    return value
