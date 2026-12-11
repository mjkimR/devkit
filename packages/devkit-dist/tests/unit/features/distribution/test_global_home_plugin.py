"""The distsupport.global_home plugin isolates the global home in-process without touching HOME."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from devkit_dist.features.distribution.repositories import home

_HOME_AT_IMPORT = os.environ.get("HOME")
_SEEN: list[Path] = []


@pytest.mark.parametrize("run", [0, 1])
def test_user_home_is_a_fresh_empty_directory_per_test(run: int, global_home: Path) -> None:
    resolved = home.user_home()

    assert resolved == global_home
    assert resolved.is_dir()
    assert list(resolved.iterdir()) == []
    assert os.environ.get("HOME") == _HOME_AT_IMPORT
    assert resolved != Path.home()
    assert resolved not in _SEEN
    _SEEN.append(resolved)


def test_global_home_differs_from_tmp_path(global_home: Path, tmp_path: Path) -> None:
    assert home.user_home() == global_home
    assert not global_home.is_relative_to(tmp_path)
