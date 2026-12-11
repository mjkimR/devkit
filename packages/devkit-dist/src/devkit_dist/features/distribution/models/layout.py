"""Where one installation keeps its state and deploys its files, relative to its root.

A workspace installation is rooted at the project (``WORKSPACE_LAYOUT``: ``.devkit/`` and the repository's agent
directories); the user-global installation is rooted at the home directory (``GLOBAL_LAYOUT``: ``.config/devkit/``
and the hosts' user asset directories, CAP-DIST-global-scope). Both use the same receipt, lock, journal and
ownership mechanics; the layout only says where things are.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from devkit_dist.features.distribution.models.settings import GLOBAL_DIRS


@dataclass(frozen=True)
class Layout:
    """One installation's state directory and destinations; every path is canonical and relative to its root."""

    # The state directory: ``config.toml``, ``installation.json``, ``managed/`` and ``transient/``.
    state: str
    # Agent name -> (skill directory, subagent directory) of its native projections.
    native_dirs: Mapping[str, tuple[str, str]] = field(default_factory=lambda: MappingProxyType({}))
    # Further paths the receipt can never own (the workspace's root guidance file, its ``.gitignore``, ...).
    extra_metadata: frozenset[str] = frozenset()

    @property
    def receipt(self) -> str:
        return f"{self.state}/installation.json"

    @property
    def config(self) -> str:
        return f"{self.state}/config.toml"

    @property
    def managed(self) -> str:
        return f"{self.state}/managed"

    @property
    def transient(self) -> str:
        return f"{self.state}/transient"

    @property
    def journal(self) -> str:
        return f"{self.transient}/sync-journal.json"

    @property
    def lock(self) -> str:
        return f"{self.transient}/lock"

    @property
    def deployed(self) -> str:
        return f"{self.transient}/deployed.json"

    @property
    def owned_prefixes(self) -> tuple[str, ...]:
        """Destinations the receipt may own: the managed cache and every native projection directory."""
        native = sorted({f"{path}/" for paths in self.native_dirs.values() for path in paths})
        return (f"{self.managed}/", *native)

    @property
    def metadata(self) -> frozenset[str]:
        """Installation metadata the receipt can never own."""
        return frozenset({self.receipt, self.journal, self.lock, self.deployed, self.config, *self.extra_metadata})


# The workspace layout is ``services.installation.workspace.WORKSPACE_LAYOUT``, beside the workspace's own paths.
GLOBAL_LAYOUT = Layout(".config/devkit", MappingProxyType(dict(GLOBAL_DIRS)))
