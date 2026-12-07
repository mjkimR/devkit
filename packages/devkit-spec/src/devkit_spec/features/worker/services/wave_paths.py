"""Static admission of literal task boundaries, before the orchestrator adds tool outputs."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from stat import S_ISDIR
from unicodedata import normalize

from devkit_core.base.errors import UnsafePathError
from devkit_core.core.paths import normalize_relpath

from devkit_spec.base.errors import WaveOverlapError, WavePathEscapeError, WaveReservedOutputError

_RESERVED = (".devkit", ".claude", ".codex", ".agents", "AGENTS.md", "CLAUDE.md")


@dataclass(frozen=True)
class _Boundary:
    wave: int
    task: str
    literal: str
    path: Path


def _intersects(first: Path, second: Path) -> bool:
    return first.is_relative_to(second) or second.is_relative_to(first)


def _comparison_key(path: Path, ignore_case: bool) -> Path:
    return Path(normalize("NFD", str(path)).casefold()) if ignore_case else path


def _destination(root: Path, task: str, literal: str, reserved: dict[Path, Path], ignore_case: bool) -> Path:
    if literal and Path(literal) == Path("."):
        return Path(".")
    try:
        if any(char in literal for char in "*?[]\\"):
            raise ValueError("nonliteral path")
        relative = normalize_relpath(literal)
        ancestor = root / relative
        missing = []
        # Resolve an existing symlink strictly, even when its declared child does not exist yet.
        while True:
            try:
                ancestor.lstat()
                break
            except (FileNotFoundError, NotADirectoryError):
                missing.append(ancestor.name)
                ancestor = ancestor.parent
        # stat follows the raw symlink chain: a regular file or a missing component
        # followed by /.. is untraversable even when realpath can simplify the spelling.
        mode = ancestor.stat().st_mode
        existing = ancestor.resolve(strict=True)
        if missing and not S_ISDIR(mode) and _comparison_key(existing, ignore_case) not in reserved:
            raise ValueError("ancestor is not a directory")
        return _comparison_key(existing.joinpath(*reversed(missing)), ignore_case).relative_to(
            _comparison_key(root, ignore_case)
        )
    except (OSError, RuntimeError, ValueError, UnsafePathError) as exc:
        raise WavePathEscapeError(f"{task} has an escaping or unresolvable boundary {literal!r}") from exc


def _reservations(root: Path, unit: Path, ignore_case: bool) -> dict[Path, Path]:
    """Resolve the fixed reservation set, including explicit Unit records that may be symlinks."""
    reserved: dict[Path, Path] = {}
    records = (unit / "tasks.md", unit / "reconcile.md", unit / "envelopes")
    for path in (unit, *records, *(root / name for name in _RESERVED)):
        label = path.relative_to(root)
        reserved.setdefault(_comparison_key(path, ignore_case), label)
        try:
            path.stat()
            backing = path.resolve(strict=True)
        except (OSError, RuntimeError):
            # Its spelling stays reserved. A declaration crossing an unresolved link
            # gets its own path error during admission, in declaration order.
            continue
        reserved.setdefault(_comparison_key(backing, ignore_case), label)
    return reserved


def check_wave_paths(root: Path, unit: Path, declarations: Iterable[tuple[int, str, str]]) -> None:
    """Check (wave, task ID, literal path) declarations in phase and declaration order."""
    root = root.resolve(strict=True)
    unit = root / unit
    # A graph always came from tasks.md. Its alternative spelling probes the workspace's
    # case semantics without creating a file or assuming every macOS volume folds case.
    try:
        ignore_case = (unit / "tasks.md").samefile(unit / "TASKS.MD")
    except OSError:
        ignore_case = False
    reserved = _reservations(root, unit, ignore_case)

    boundaries = [
        _Boundary(wave, task, literal, _destination(root, task, literal, reserved, ignore_case))
        for wave, task, literal in declarations
    ]
    for item in boundaries:
        literal_path = _comparison_key(root / item.literal, ignore_case)
        destination = _comparison_key(root, ignore_case) / item.path
        reservation = next(
            (
                label
                for path, label in reserved.items()
                if _intersects(destination, path) or _intersects(literal_path, path)
            ),
            None,
        )
        if item.path == Path("."):
            reservation = Path(".")
        if reservation is not None:
            raise WaveReservedOutputError(
                f"{item.task} boundary {item.literal!r} intersects reserved {reservation.as_posix()!r}"
            )

    seen: dict[int, list[_Boundary]] = {}
    for item in boundaries:
        same_wave = seen.setdefault(item.wave, [])
        for other in same_wave:
            if item.task != other.task and _intersects(item.path, other.path):
                raise WaveOverlapError(
                    f"Wave {item.wave}: {other.task} {other.literal!r} ({other.path.as_posix()}) and "
                    f"{item.task} {item.literal!r} ({item.path.as_posix()}) intersect"
                )
        same_wave.append(item)
