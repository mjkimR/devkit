"""The user's home directory, the root of the user-global installation (CAP-DIST-global-scope).

Every global read and write starts from ``user_home()``; callers look it up through this module
(``home.user_home()``), so one replacement isolates it, as the test plugin ``distsupport.global_home`` does.
``XDG_CONFIG_HOME`` is deliberately not read: one home directory has exactly one global installation.
"""

from __future__ import annotations

from pathlib import Path


def user_home() -> Path:
    """The home directory as ``Path.home()`` names it, unresolved."""
    return Path.home()
