"""The manifest ``model.toml``: the rules a model represents or not, and each configuration with its expected result.

```toml
[rules]
model = ["INV-x#one-owner"]        # the rules the model represents
uncovered = ["INV-x#named-owner"]  # the other rules

[[run]]
config = "Holds.cfg"               # a .cfg file of the directory
module = "Ownership"               # its module, the file Ownership.tla
expect = "holds"                   # holds | invariant | temporal
# violates = "OneOwner"            # the invariant that must be violated, exactly with expect = "invariant"
# timeout_seconds = 600            # the time limit of the run (default DEFAULT_TIMEOUT_SECONDS)
```

``parse_manifest`` checks the form alone; ``services.validation`` checks it against the document and the files.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass

from devkit_docs.features.invariant_models.models.source import CONFIG_SUFFIX, MANIFEST

HOLDS = "holds"
INVARIANT = "invariant"
TEMPORAL = "temporal"
EXPECTATIONS = (HOLDS, INVARIANT, TEMPORAL)
DEFAULT_TIMEOUT_SECONDS = 600

LISTS = ("model", "uncovered")
_REQUIRED = ("config", "module", "expect")
_RUN_KEYS = (*_REQUIRED, "violates", "timeout_seconds")
# A leading '-' or '.' would read as an option of TLC or a hidden file.
_CONFIG_NAME = re.compile(r"[^\s/\\\0.-][^/\\\0\r\n]*\.cfg")
_MODULE_NAME = re.compile(r"[A-Za-z0-9_]+", re.ASCII)
_INVARIANT_NAME = re.compile(r"\S+")


class ManifestFormatError(ValueError):
    """The text is no manifest; ``problems`` names each entry that fails and why."""

    def __init__(self, *problems: str) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class Run:
    """One ``[[run]]`` entry; ``timeout_seconds`` is ``None`` when the entry sets none."""

    config: str
    module: str
    expect: str
    violates: str | None = None
    timeout_seconds: int | None = None

    @property
    def expected(self) -> str:
        """The expected result as reports write it: ``holds``, ``invariant:<name>`` or ``temporal``."""
        return f"{INVARIANT}:{self.violates}" if self.expect == INVARIANT else self.expect

    @property
    def time_limit(self) -> int:
        return self.timeout_seconds if self.timeout_seconds is not None else DEFAULT_TIMEOUT_SECONDS

    def to_dict(self) -> dict[str, object]:
        return {
            "config": self.config,
            "module": self.module,
            "expect": self.expect,
            "violates": self.violates,
            "timeout_seconds": self.timeout_seconds,
        }


@dataclass(frozen=True)
class Manifest:
    """``model`` and ``uncovered`` are rule IDs as written; ``runs`` keeps the order of the file."""

    model: tuple[str, ...]
    uncovered: tuple[str, ...]
    runs: tuple[Run, ...]


def parse_manifest(data: bytes | None) -> Manifest:
    """The manifest in ``data`` (``None``: there is no file); ``ManifestFormatError`` naming every failing entry."""
    if data is None:
        raise ManifestFormatError(f"{MANIFEST} is missing")
    try:
        table = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ManifestFormatError(f"{MANIFEST} is no valid TOML: {exc}") from None
    problems = [f"unknown key {key!r}" for key in sorted(set(table) - {"rules", "run"})]
    lists = _lists(table.get("rules"), problems)
    runs = _runs(table.get("run"), problems)
    if problems:
        raise ManifestFormatError(*problems)
    return Manifest(lists["model"], lists["uncovered"], tuple(runs))


def _lists(value: object, problems: list[str]) -> dict[str, tuple[str, ...]]:
    if not isinstance(value, Mapping):
        problems.append("[rules]: expected a table with the lists model and uncovered")
        return {}
    problems.extend(f"[rules]: unknown key {key!r}" for key in sorted(set(value) - set(LISTS)))
    found: dict[str, tuple[str, ...]] = {}
    for name in LISTS:
        items = value.get(name)
        if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
            problems.append(f"[rules] {name}: expected a list of rule IDs <INV ID>#<slug>")
            continue
        found[name] = tuple(items)
    return found


def _runs(value: object, problems: list[str]) -> list[Run]:
    if not isinstance(value, list) or not value:
        problems.append("[[run]]: expected one entry per .cfg file, found none")
        return []
    found: list[Run] = []
    for position, entry in enumerate(value, start=1):
        if not isinstance(entry, Mapping):
            problems.append(f"[[run]] {position}: expected a table")
            continue
        config = entry.get("config")
        where = f"[[run]] {config if isinstance(config, str) and config else position}"
        failing = _run_problems(entry)
        if failing:
            problems.extend(f"{where}: {problem}" for problem in failing)
        else:
            found.append(Run(**entry))
    return found


def _run_problems(entry: Mapping[str, object]) -> list[str]:
    problems = [f"unknown key {key!r}" for key in sorted(set(entry) - set(_RUN_KEYS))]
    problems += [f"{key} is missing" for key in _REQUIRED if key not in entry]
    config, module, expect = (entry.get(key) for key in _REQUIRED)
    if "config" in entry and not (isinstance(config, str) and _CONFIG_NAME.fullmatch(config)):
        problems.append(f"config must be the name of a {CONFIG_SUFFIX} file in the directory, got {config!r}")
    if "module" in entry and not (isinstance(module, str) and _MODULE_NAME.fullmatch(module)):
        problems.append(f"module must be a module name without path and suffix, got {module!r}")
    if "expect" in entry and expect not in EXPECTATIONS:
        problems.append(f"expect must be one of {', '.join(EXPECTATIONS)}, got {expect!r}")
    violates = entry.get("violates")
    if expect == INVARIANT and "violates" not in entry:
        problems.append('expect = "invariant" needs violates, the invariant that must be violated')
    elif expect in (HOLDS, TEMPORAL) and "violates" in entry:
        problems.append('violates is allowed only with expect = "invariant"')
    elif "violates" in entry and not (isinstance(violates, str) and _INVARIANT_NAME.fullmatch(violates)):
        problems.append(f"violates must be the name of an invariant, got {violates!r}")
    limit = entry.get("timeout_seconds")
    if "timeout_seconds" in entry and (type(limit) is not int or limit < 1):
        problems.append(f"timeout_seconds must be a positive integer, got {limit!r}")
    return problems
