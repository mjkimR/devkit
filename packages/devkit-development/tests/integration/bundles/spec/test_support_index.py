"""Exercise the support snapshots from spec-delegate in a partially staged checkout."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw
from spec_support.scope import GIT_ENV, git, write

DELEGATE = "skills/spec-delegate/SKILL.md"


def _snapshot(root: Path) -> list[str]:
    step = raw(DELEGATE).split("2. Before briefing", 1)[1].split("\n3. ", 1)[0]
    commands = re.findall(r"```bash\n(.*?)```", step, re.S)
    assert commands
    result = subprocess.run(
        ["bash", "-ec", "\n".join(commands)],
        cwd=root,
        env={**os.environ, **GIT_ENV},
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.splitlines()


def test_staging_alone_changes_the_snapshot_even_inside_scout_materials(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    path = "materials/notes.md"
    notes = write(tmp_path, path, "base\n")
    git(tmp_path, "add", path)
    git(tmp_path, "commit", "-qm", "base")
    notes.write_text("replacement\n")
    replacement = git(tmp_path, "hash-object", "-w", path)
    notes.write_text("staged\n")
    git(tmp_path, "add", path)
    notes.write_text("working\n")

    before = _snapshot(tmp_path)
    assert _snapshot(tmp_path) == before
    assert git(tmp_path, "show", f":{path}") == "staged"
    assert notes.read_text() == "working\n"

    status = git(tmp_path, "status", "--short")
    git(tmp_path, "update-index", "--cacheinfo", "100644", replacement, path)
    after = _snapshot(tmp_path)
    assert git(tmp_path, "status", "--short") == status
    assert after != before
    tree, head, index = before
    assert head == git(tmp_path, "rev-parse", "HEAD")
    assert after[:2] == [tree, head]
    assert after[2] != index
    assert git(tmp_path, "show", f":{path}") == "replacement"
    assert notes.read_text() == "working\n"


def test_snapshot_fails_when_git_cannot_read_the_real_index(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    git(tmp_path, "commit", "--allow-empty", "-qm", "base")
    (tmp_path / ".git/index").write_bytes(b"invalid index")
    with pytest.raises(subprocess.CalledProcessError):
        _snapshot(tmp_path)


def test_support_comparisons_cover_the_real_index_and_preserve_edits() -> None:
    delegate = raw(DELEGATE)
    assert_rule(delegate, "git ls-files --stage -z", "git hash-object --stdin")
    assert_rule(delegate, "unchanged HEAD", "real index", "even for Scout")
    assert_rule(delegate, "mismatch", "reject", "preserve", "concurrent edits")
    assert_rule(delegate, "lens batch", "real index", "fails the whole batch")
    assert_rule(delegate, "rerun of a missing lens", "real index", "equal the batch's first")
