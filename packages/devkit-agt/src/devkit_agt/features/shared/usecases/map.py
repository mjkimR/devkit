"""``MapShared``: the shared symbols a task can see and the functions of the package it works in."""

from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path, PurePosixPath

from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_agt.features.shared.models.config import SharedConfig, contains
from devkit_agt.features.shared.models.errors import TopicUnknownError
from devkit_agt.features.shared.models.listing import Module, SharedMap
from devkit_agt.features.shared.repositories.config import load_shared_config
from devkit_agt.features.shared.repositories.source import SourceRepository
from devkit_agt.features.shared.services.layout import counts, is_test_file, source_base

FUNCTION_LIMIT = 1000


def _directory(root: Path, value: str) -> str:
    """``--for`` as a normalized workspace-relative path; a relative value is read from the workspace root."""
    path = Path(os.path.normpath(root / value))
    if not value.strip() or not path.is_relative_to(root):
        raise ArgumentError(
            f"--for {value!r} is not a directory inside the workspace {root}",
            target_files=["--for"],
            fix="Pass the directory the task works in, relative to the workspace root",
        )
    return path.relative_to(root).as_posix()


def _check_topics(selected: Sequence[str], config: SharedConfig | None) -> None:
    known = config.topics if config else ()
    if unknown := [name for name in selected if name not in known]:
        listed = ", ".join(known) or "none"
        raise TopicUnknownError(
            f"unknown topic: {', '.join(unknown)}; configured topics: {listed}",
            fix="Pass a configured topic to --topic, or omit it to list the topics",
        )


def _below(value: str, package: str, base: str, source: SourceRepository) -> str:
    """The ``--functions`` directory relative to the source directory; it takes a name of the map or a workspace path."""
    if value in ("", "."):
        return "."
    root = PurePosixPath(package) / base
    normalized = os.path.normpath(value)
    for candidate in ((root / normalized).as_posix(), normalized):
        if (source.root / candidate).is_dir() and contains(root.as_posix(), candidate):
            return PurePosixPath(candidate).relative_to(root).as_posix()
    raise ArgumentError(
        f"--functions {value}: no such directory below {root}",
        target_files=["--functions"],
        fix="Pass a directory that a FEATURE line of the map names, or omit the value",
    )


class MapShared(BaseUseCase):
    def execute(
        self, root: Path, target: str, *, topics: Sequence[str] = (), functions: str | None = None
    ) -> SharedMap:
        """The map for a task in ``target``. ``functions`` asks for names: ``""`` for the package, else one directory."""
        source = SourceRepository(root)
        directory = _directory(source.root, target)
        config = load_shared_config(source.root)
        _check_topics(topics, config)
        symbols, warnings = source.symbols(config, directory) if config else ([], [])
        package = source.package_of(source.existing_directory(directory))
        names = [name for name in source.python_files(package) if not is_test_file(name)] if package else []
        base = source_base(names)
        inside = [name for name in names if base == "." or name.startswith(f"{base}/")]
        marked = frozenset((item.path, item.marker.symbol) for item in symbols)
        modules = [
            module
            for name in inside
            if package and (module := source.module(package, base, name, marked)) and module.functions
        ]
        shown: list[Module] | None = None
        features = counts(modules)
        too_many = False
        if functions is not None:
            below = _below(functions, package, base, source) if package and names else "."
            shown = [module for module in modules if contains(below, module.path)]
            too_many = sum(len(module.functions) for module in shown) > FUNCTION_LIMIT
            if too_many:
                features = counts(shown, below)
                shown = []
        return SharedMap(
            target=directory,
            configured=config is not None,
            package=package,
            source=(PurePosixPath(package) / base).as_posix() if package else None,
            topics=config.topics if config else (),
            symbols=tuple(symbols),
            features=features,
            functions=sum(len(module.functions) for module in modules),
            python=bool(names),
            modules=tuple(shown) if shown is not None else None,
            too_many=too_many,
            selected=tuple(dict.fromkeys(topics)),
            notices=tuple(warnings),
        )
