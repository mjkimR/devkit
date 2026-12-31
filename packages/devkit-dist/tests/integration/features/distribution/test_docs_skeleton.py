"""A previously selected skeleton cannot move a project implicitly."""

from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import ConflictError
from devkit_dist.features.distribution.services.installation.inventory import Seed
from devkit_dist.features.distribution.usecases.sync import _plan_seeds
from devkit_dist.features.project.models.receipt import SeededRecord


@pytest.mark.parametrize("locked", [True, False])
@pytest.mark.parametrize("mixed", [True, False])
@pytest.mark.parametrize(
    "previous",
    [
        "steering/custom.md",
        "decisions/2026-10/custom.md",
        "_archive/domain/custom.md",
        "_archive/decisions/2026-10/custom.md",
        "roadmap/_archive/custom.md",
        "work/roadmap/_archive/custom.md",
    ],
)
def test_grouped_seed_refuses_legacy_root_before_writing(
    tmp_path: Path, locked: bool, mixed: bool, previous: str
) -> None:
    old = tmp_path / "docs" / previous
    old.parent.mkdir(parents=True)
    old.write_text("keep")
    dest = "docs/reference/background/glossary.yaml"
    target = tmp_path / dest
    if mixed:
        target.parent.mkdir(parents=True)
        target.write_bytes(b"customized")
    selected = {dest: Seed("docs", "docs-skeleton", Content(b"terms: []", 0o644))}
    old_path = "docs/steering/glossary.yaml"
    recorded = {old_path: SeededRecord("docs", "docs-skeleton", old_path)}
    with pytest.raises(ConflictError, match=r"custom\.md") as caught:
        _plan_seeds(tmp_path, selected, recorded, {}, [], locked=locked)
    assert caught.value.code == "SYNC_CONFLICT"
    assert caught.value.fix and "manually" in caught.value.fix
    assert (target.read_bytes() if target.exists() else None) == (b"customized" if mixed else None)
    assert _plan_seeds(tmp_path, {}, recorded, {}, [], locked=locked) == ()
    assert old.read_text() == "keep"
    old.rename(tmp_path / "saved")
    changes: dict[str, Content | None] = {}
    _plan_seeds(tmp_path, selected, recorded, changes, [], locked=locked)
    assert set(changes) == (set() if mixed else {dest})
    if mixed:
        assert target.read_bytes() == b"customized"
