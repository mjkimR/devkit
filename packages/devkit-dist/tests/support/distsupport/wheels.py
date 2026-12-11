"""Content-addressed wheel cache shared by the pytest-xdist workers of one test run.

A test that needs a built wheel calls ``build_wheel(project, out_dir, cache=...)`` instead of running ``uv build``
itself. The cache key covers every relative path, file byte and mode bit of ``project`` (generated caches excluded),
the bytes of any extra ``inputs`` the build reads and the builder identity; for ``UvBuilder`` that identity covers
the uv version, the options, the working directory relative to the project and the build-relevant environment
variables (``BUILD_ENV_PREFIXES``). A miss builds into a private temporary
directory inside the cache and renames it into place, so concurrent workers never observe a partial entry; the
loser of a race discards its own build. Callers receive a private copy in ``out_dir`` and may mutate it freely.

``session_cache_dir(tmp_path_factory)`` is the documented location: one directory under pytest's temporary root of
the current run, shared by every xdist worker and removed with pytest's normal temporary-directory retention. It is
never inside the repository.

``workspace_closure(root, projects)`` expands workspace member directories with every member their runtime
``[project] dependencies`` reach, so ``workspace_wheels`` callers name only the packages under test and a new pin
between members needs no edit to their lists.
"""

from __future__ import annotations

import functools
import hashlib
import os
import re
import shutil
import stat
import subprocess
import tempfile
import tomllib
from collections import deque
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import pytest
from packaging.requirements import Requirement  # pytest depends on packaging, so every distsupport user has it.

Builder = Callable[[Path, Path], object]
"""Build exactly one wheel for the project (first argument) into the empty directory (second argument)."""

# Generated caches and environments never ship in a wheel and churn while tests run.
SKIPPED_NAMES = frozenset({"__pycache__", ".DS_Store", ".venv", ".git", "dist", ".pytest_cache", ".ruff_cache"})
SKIPPED_SUFFIXES = (".pyc",)
_KEY_VERSION = "2"
# Environment variables that can change what `uv build` produces: uv settings, reproducible-build timestamps, the
# interpreter lookup and the active environment. Only these join the key; per-process noise such as
# PYTEST_CURRENT_TEST or PYTEST_XDIST_WORKER differs between tests and workers that build identical wheels.
BUILD_ENV_PREFIXES = ("UV_", "SOURCE_DATE_EPOCH", "PYTHON", "VIRTUAL_ENV", "PATH")


def session_cache_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return the cache directory shared by every xdist worker of this pytest run."""
    base = tmp_path_factory.getbasetemp()
    # xdist gives each worker `<run root>/popen-gwN`; the run root is shared by the controller and all workers.
    root = base.parent if os.environ.get("PYTEST_XDIST_WORKER") else base
    path = root / "wheel-cache"
    path.mkdir(exist_ok=True)
    return path


@pytest.fixture(scope="session")
def wheel_cache(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Session cache directory; import this fixture into a conftest to share it by name."""
    return session_cache_dir(tmp_path_factory)


@functools.cache
def _uv_version() -> str:
    return subprocess.run(["uv", "--version"], check=True, capture_output=True, text=True).stdout.strip()


@dataclass(frozen=True)
class UvBuilder:
    """Run ``uv build <project> --wheel *options --out-dir <out>`` from ``cwd`` (default: the project).

    Keep options free of per-test absolute paths so the identity stays stable: give a constraints file relative to
    ``cwd`` and pass it as ``build_wheel(inputs=...)`` so its bytes join the key. ``cwd`` joins the identity as its
    path relative to the project, so per-test roots with the same layout still share entries; files under ``cwd``
    that the build reads (configuration, constraints) belong in ``inputs``.
    """

    options: tuple[str, ...] = ()
    cwd: Path | None = None
    env: Mapping[str, str] | None = None

    def identity_for(self, project: Path) -> str:
        """Name this build of ``project``: uv version, options, relative ``cwd`` and build-relevant environment."""
        cwd = os.path.relpath(self.cwd or project, project)
        source = os.environ if self.env is None else self.env  # `env=None` inherits the process environment.
        env = sorted((k, v) for k, v in source.items() if k.startswith(BUILD_ENV_PREFIXES))
        return "\0".join(("uv-build", _uv_version(), *self.options, "cwd", cwd, "env", *(f"{k}={v}" for k, v in env)))

    def __call__(self, project: Path, out_dir: Path) -> None:
        result = subprocess.run(
            ["uv", "build", str(project), "--wheel", *self.options, "--out-dir", str(out_dir)],
            cwd=self.cwd or project,
            env=None if self.env is None else dict(self.env),
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(f"uv build failed for {project}:\n{result.stdout}{result.stderr}")


def builder_identity(builder: Builder, project: Path) -> str:
    """Name a builder for the key: its ``identity_for(project)``, its declared ``identity`` or its qualified name."""
    identity_for = getattr(builder, "identity_for", None)
    if callable(identity_for):
        named = identity_for(project)
        if isinstance(named, str):
            return named
    declared = getattr(builder, "identity", None)
    if isinstance(declared, str):
        return declared
    return f"{getattr(builder, '__module__', '?')}.{getattr(builder, '__qualname__', repr(builder))}"


def _skipped(name: str) -> bool:
    return name in SKIPPED_NAMES or name.endswith(SKIPPED_SUFFIXES)


def content_key(project: Path, *, identity: str, inputs: Iterable[Path] = ()) -> str:
    """Digest relative paths, file bytes and mode bits of ``project`` plus the inputs and builder identity."""
    digest = hashlib.sha256()

    def add(*parts: str | bytes) -> None:
        for part in parts:
            raw = part.encode() if isinstance(part, str) else part
            digest.update(len(raw).to_bytes(8, "big") + raw)

    add("key", _KEY_VERSION, "identity", identity)
    for directory, names, files in os.walk(project):
        names[:] = sorted(n for n in names if not _skipped(n))
        base = Path(directory)
        relative_dir = base.relative_to(project).as_posix()
        add("dir", relative_dir, oct(stat.S_IMODE(base.stat().st_mode)))
        for name in sorted(f for f in files if not _skipped(f)):
            path = base / name
            info = path.lstat()
            relative = (base / name).relative_to(project).as_posix()
            if stat.S_ISLNK(info.st_mode):
                add("link", relative, os.readlink(path))
            else:
                add("file", relative, oct(stat.S_IMODE(info.st_mode)), path.read_bytes())
    for path in inputs:
        add("input", path.read_bytes() if path.exists() else b"\0missing")
    return digest.hexdigest()


def build_wheel(
    project: Path,
    out_dir: Path,
    *,
    cache: Path,
    builder: Builder | None = None,
    identity: str | None = None,
    inputs: Sequence[Path] = (),
) -> Path:
    """Return ``out_dir/<wheel>``: a private copy of the cached wheel for ``project``, building it on a miss.

    ``builder`` defaults to ``UvBuilder()``; ``identity`` overrides the builder's identity in the key (use it when
    a builder's behavior depends on state its name does not show); ``inputs`` are files outside ``project`` that
    the build reads.
    """
    builder = builder or UvBuilder()
    key = content_key(project, identity=identity or builder_identity(builder, project), inputs=inputs)
    entry = cache / key
    if not entry.is_dir():
        cache.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix=".building-", dir=cache))
        try:
            builder(project, staging)
            built = list(staging.glob("*.whl"))
            if len(built) != 1:  # uv also writes a `.gitignore` beside the wheel.
                raise RuntimeError(f"{project}: expected exactly one built wheel, found {sorted(built)}")
            try:
                staging.rename(entry)  # Atomic publish; fails if another worker published the same key first.
            except OSError:
                if not entry.is_dir():
                    raise
        finally:
            shutil.rmtree(staging, ignore_errors=True)
    (wheel,) = entry.glob("*.whl")
    out_dir.mkdir(parents=True, exist_ok=True)
    return Path(shutil.copyfile(wheel, out_dir / wheel.name))


def _normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()  # PEP 503


def _workspace_members(root: Path) -> dict[str, tuple[str, list[str]]]:
    """Map each member directory (relative to ``root``) to its normalized name and runtime dependency names."""
    workspace = tomllib.loads((root / "pyproject.toml").read_text())["tool"]["uv"]["workspace"]
    members: dict[str, tuple[str, list[str]]] = {}
    for pattern in workspace.get("members", ()):
        for directory in sorted(root.glob(pattern)):
            manifest = directory / "pyproject.toml"
            if not manifest.is_file():
                continue
            project = tomllib.loads(manifest.read_text())["project"]
            requires = [_normalize(Requirement(item).name) for item in project.get("dependencies", ())]
            members[directory.relative_to(root).as_posix()] = (_normalize(project["name"]), requires)
    return members


def workspace_closure(root: Path, projects: Iterable[str], *, exclude: Iterable[str] = ()) -> list[str]:
    """Return ``projects`` plus every workspace member their runtime dependencies reach, minus ``exclude``.

    ``projects`` and ``exclude`` are member directories relative to ``root`` (e.g. ``packages/devkit-docs``).
    Members come from the root ``[tool.uv.workspace] members`` globs; only ``[project] dependencies`` are followed
    (no extras or dependency groups; markers ignored) and requirements on non-members are skipped. The result lists
    the requested projects in their given order, then the added members breadth-first, each once. An excluded member
    is omitted and its own dependencies are not followed through it. An unknown directory raises ``ValueError``.
    """
    members = _workspace_members(root)
    by_name = {name: directory for directory, (name, _) in members.items()}
    requested, excluded = list(projects), set(exclude)
    unknown = sorted({*requested, *excluded} - members.keys())
    if unknown:
        raise ValueError(f"not workspace members of {root}: {', '.join(unknown)}")
    closure: list[str] = []
    queue = deque(requested)
    while queue:
        directory = queue.popleft()
        if directory in excluded or directory in closure:
            continue
        closure.append(directory)
        queue.extend(by_name[name] for name in members[directory][1] if name in by_name)
    return closure


def workspace_wheels(
    root: Path,
    projects: Iterable[str],
    out_dir: Path,
    *,
    cache: Path,
    env: Mapping[str, str] | None = None,
    exclude: Iterable[str] = (),
) -> list[Path]:
    """Build ``workspace_closure(root, projects, exclude=exclude)`` into ``out_dir``, one wheel per member.

    ``projects`` names only the packages under test (directories relative to ``root``, e.g.
    ``packages/devkit-docs``); workspace members they depend on at runtime join automatically. Each build is
    equivalent to ``uv build --package <name> --wheel`` from ``root``; the root ``.gitignore`` joins the key because
    the build backend applies it.
    """
    builder = UvBuilder(env=env)
    return [
        build_wheel(root / project, out_dir, cache=cache, builder=builder, inputs=(root / ".gitignore",))
        for project in workspace_closure(root, projects, exclude=exclude)
    ]
