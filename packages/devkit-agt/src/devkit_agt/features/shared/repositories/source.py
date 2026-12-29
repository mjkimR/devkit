"""Reads marked symbols and Python functions from the workspace, on every call afresh.

Files are found through the ``WorkspaceCache`` of the rules engine, so ignored files, pinned copies and dependency
directories are left out in the same way as for the rules.
"""

from __future__ import annotations

import ast
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

from devkit_agt.features.rules import WorkspaceCache, on_disk_spelling
from devkit_agt.features.shared.models.config import SharedConfig
from devkit_agt.features.shared.models.errors import MarkerInvalidWarning
from devkit_agt.features.shared.models.listing import Module, SharedSymbol
from devkit_agt.features.shared.models.marker import SUFFIXES, parse_markers

MANIFESTS = ("pyproject.toml", "package.json")


def without_links(paths: Iterable[Path]) -> list[Path]:
    """``paths`` without each symlink whose target is among them, so that one file is read under one name."""
    listed = list(paths)
    files = {path for path in listed if not path.is_symlink()}
    return [path for path in listed if path in files or path.resolve() not in files]


class SourceRepository:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.cache = WorkspaceCache(self.root)

    def existing_directory(self, directory: str) -> str:
        """The nearest existing directory at or above the workspace-relative ``directory``."""
        path = self.root / directory
        while not path.is_dir():
            path = path.parent
        return path.relative_to(self.root).as_posix()

    def package_of(self, directory: str) -> str | None:
        """The nearest directory at or above ``directory`` with a package manifest; ``None`` when there is none."""
        path = PurePosixPath(directory)
        for candidate in (path, *path.parents):
            if any((self.root / candidate / name).is_file() for name in MANIFESTS):
                return candidate.as_posix()
        return None

    def _files(self, config: SharedConfig, directory: str) -> list[Path]:
        """Select files and directories from the same workspace listing as the placement rule."""
        visible = set()
        for entry in config.paths:
            if entry.visible_to(directory):
                path = self.root / entry.path
                # Follow directory links but keep the file name that the workspace walk sees.
                selected = path.resolve() if path.is_dir() else path.parent.resolve() / path.name
                visible.add(on_disk_spelling(self.root, selected))
        if not visible:
            return []
        return [
            path
            for path in self.cache.find_files(self.root, extensions=SUFFIXES)
            if path in visible or not visible.isdisjoint(path.parents)
        ]

    def symbols(self, config: SharedConfig, directory: str) -> tuple[list[SharedSymbol], list[MarkerInvalidWarning]]:
        """The markers visible to a task in ``directory`` and a warning per marker that cannot be shown."""
        files = [self.cache.relative_name(path) for path in without_links(self._files(config, directory))]
        found: list[SharedSymbol] = []
        warnings: list[MarkerInvalidWarning] = []
        for name in sorted(files):
            markers, problems = parse_markers(self.cache.read_text(name), name)
            defects = [(item.line, item.message) for item in problems]
            for marker in markers:
                if marker.topic in config.topics:
                    found.append(SharedSymbol(name, marker))
                else:
                    defects.append((marker.line, f"the topic {marker.topic} is not configured"))
            warnings += [
                MarkerInvalidWarning(f"{name}:{line}: {message}", target_files=[name])
                for line, message in sorted(defects)
            ]
        return found, warnings

    def python_files(self, package: str) -> list[str]:
        """The Python files of ``package`` relative to it, those of a package nested in it left out."""
        base = self.root / package
        nested: dict[Path, bool] = {base: False}

        def is_nested(directory: Path) -> bool:
            if directory not in nested:
                own = any((directory / name).is_file() for name in MANIFESTS)
                nested[directory] = own or is_nested(directory.parent)
            return nested[directory]

        return [
            path.relative_to(base).as_posix()
            for path in without_links(self.cache.find_files(base, extensions=(".py",)))
            if not is_nested(path.parent)
        ]

    def module(self, package: str, base: str, name: str, marked: frozenset[tuple[str, str]]) -> Module | None:
        """The unmarked top-level functions of the package file ``name``, named relative to ``base``; ``None`` for a
        file that does not parse, which the linter reports."""
        path = (PurePosixPath(package) / name).as_posix()
        try:
            tree = self.cache.get_python_ast(path)
        except (SyntaxError, ValueError):
            return None
        functions = tuple(
            node.name
            for node in tree.body
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and (path, node.name) not in marked
        )
        return Module(PurePosixPath(name).relative_to(base).as_posix() if base != "." else name, functions)
