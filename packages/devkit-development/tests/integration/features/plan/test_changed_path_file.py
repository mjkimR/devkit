"""The replacement of the plan changed-path file: exact bytes, private mode and an intact file after a failure."""

from __future__ import annotations

import os
import stat
from pathlib import Path

import pytest

from devkit_adaptive.features.plan.repositories.git import write_changed

from .conftest import plan_dir


@pytest.mark.contract("CAP-DLV-adaptive-kernel#check-inputs")
def test_paths_that_are_not_utf8_keep_their_bytes(repo: Path) -> None:
    name = b"src/\xff.txt".decode("utf-8", "surrogateescape")

    target = write_changed(repo, "engine", [name, "src/a.py", name])

    assert target == plan_dir(repo) / "engine.changed"
    assert target.read_bytes() == b"src/a.py\nsrc/\xff.txt\n"


def test_each_write_leaves_the_file_private_to_its_user(repo: Path) -> None:
    target = write_changed(repo, "engine", ["src/a.py"])
    assert stat.S_IMODE(target.stat().st_mode) == 0o600

    target.chmod(0o644)
    write_changed(repo, "engine", ["src/b.py"])
    assert stat.S_IMODE(target.stat().st_mode) == 0o600


def test_a_failed_replacement_keeps_the_file_and_leaves_no_temporary(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = write_changed(repo, "engine", ["src/a.py"])

    def refuse(*_: object, **__: object) -> None:
        raise PermissionError("refused")

    monkeypatch.setattr(os, "replace", refuse)
    with pytest.raises(PermissionError):
        write_changed(repo, "engine", ["src/b.py"])

    assert target.read_bytes() == b"src/a.py\n"
    assert [path.name for path in target.parent.iterdir()] == [target.name]
