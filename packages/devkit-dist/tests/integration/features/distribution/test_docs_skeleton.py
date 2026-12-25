"""A previously selected skeleton cannot move a project implicitly."""

from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import ConflictError
from devkit_dist.features.distribution.services.installation.inventory import Seed
from devkit_dist.features.distribution.usecases.sync import _plan_seeds


@pytest.mark.parametrize("locked", [True, False])
def test_grouped_seed_refuses_legacy_root_before_writing(tmp_path: Path, locked: bool) -> None:
    old = tmp_path / "docs/steering/custom.md"
    old.parent.mkdir(parents=True)
    old.write_text("keep")
    dest = "docs/reference/background/glossary.yaml"
    selected = {dest: Seed("docs", "docs-skeleton", Content(b"terms: []", 0o644))}
    recorded = frozenset({"docs/steering/glossary.yaml"})
    with pytest.raises(ConflictError, match=r"custom\.md") as caught:
        _plan_seeds(tmp_path, selected, recorded, {}, [], locked=locked)
    assert caught.value.code == "SYNC_CONFLICT"
    assert not (tmp_path / dest).exists()
    assert _plan_seeds(tmp_path, {}, recorded, {}, [], locked=locked) == ()
    assert old.read_text() == "keep"
