"""``[tool.shared]`` of ``.devkit/config.toml``: the closed list of topics and the paths that hold shared symbols.

```toml
[tool.shared]
topics = ["files", "paging"]

[[tool.shared.paths]]
path = "libs/core/src"        # visible to every task

[[tool.shared.paths]]
path = "frontend/src/ui"
for = "frontend"              # visible to tasks below this directory
```
"""

from __future__ import annotations

from dataclasses import dataclass


def contains(directory: str, path: str) -> bool:
    """Whether the workspace-relative ``path`` is ``directory`` or lies below it; ``.`` is the workspace."""
    return directory == "." or path == directory or path.startswith(f"{directory}/")


@dataclass(frozen=True)
class SharedPath:
    """A configured path; ``target`` is its ``for`` directory, ``None`` when every task sees it."""

    path: str
    target: str | None = None

    def visible_to(self, directory: str) -> bool:
        return self.target is None or contains(self.target, directory)


@dataclass(frozen=True)
class SharedConfig:
    topics: tuple[str, ...]
    paths: tuple[SharedPath, ...]

    def holding(self, path: str) -> tuple[SharedPath, ...]:
        """The configured paths that contain the file ``path``."""
        return tuple(entry for entry in self.paths if contains(entry.path, path))
