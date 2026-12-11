"""Pytest plugin: isolate the user-global installation home in every test.

What: an autouse fixture replaces ``devkit_dist.features.distribution.repositories.home.user_home`` with a function
returning a fresh empty directory per test, so no in-process test reads or writes the developer's real
``<home>/.config/devkit/installation.json``. ``HOME`` and every Git/uv setting stay untouched, so tests that rely on
the developer's Git or uv configuration behave as before.

Why: workspace ``devkit sync`` and ``devkit status`` read the global installation for the overlap check
(CAP-DIST-global-scope); D9 of SPEC-dist-global-scope requires one in-process isolation point instead of changing
``HOME``.

How it is loaded: ``-p distsupport.global_home`` from the root pytest ``addopts``, ``scripts/module.sh`` and
``scripts/dist_only.sh``. When ``devkit_dist`` is not installed the fixture yields the directory without patching.

Limits: a subprocess does not see the replacement. Subprocess tests that exercise the global scope set ``HOME``
themselves; existing subprocess workspace tests are not covered by this plugin.
"""

from __future__ import annotations

import importlib
import importlib.util
from pathlib import Path

import pytest

_HOME_MODULE = "devkit_dist.features.distribution.repositories.home"


@pytest.fixture(autouse=True)
def global_home(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A fresh empty directory that ``home.user_home()`` returns for the duration of the test."""
    root = tmp_path_factory.mktemp("global-home")
    if importlib.util.find_spec("devkit_dist") is not None:
        module = importlib.import_module(_HOME_MODULE)
        monkeypatch.setattr(module, "user_home", lambda: root)
    return root
