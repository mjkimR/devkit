"""Grouped path grammar and root selection."""

from pathlib import Path

import pytest
from devkit_dist.base.docs_layout import docs_directory, grouped_path, previous_path, select_grouped
from devkit_dist.base.errors import ConfigError

from devkit_docs.base.layout import anchor_of, is_proposal_anchor
from devkit_docs.features.documents.models.archive import archive_counterpart, logical_path


def test_grouped_anchor_depth() -> None:
    anchor = "docs/work/proposals/PROP-example/proposal.md"
    assert is_proposal_anchor(anchor)
    assert anchor_of("docs/work/proposals/PROP-example/materials/x") == anchor
    assert is_proposal_anchor("docs/work/proposals/PROP-example.md")
    assert not is_proposal_anchor(anchor.replace("example/", "example/extra/"))
    assert not is_proposal_anchor(anchor.replace("work", "system"))


def test_grouped_archive() -> None:
    path = "docs/packages/mobile/_archive/work/roadmap/MS-example.md"
    live = "docs/packages/mobile/work/roadmap/MS-example.md"
    assert logical_path(path) == live
    assert archive_counterpart(live) == path
    assert archive_counterpart(path) == live
    assert grouped_path(previous_path(path)) == path
    assert archive_counterpart(path.replace("work", "system")) is None


def test_selection(tmp_path: Path) -> None:
    (tmp_path / "decisions").mkdir()
    (tmp_path / "steering").mkdir()
    assert docs_directory(tmp_path, "steering") == "reference/background"
    (tmp_path / "steering" / "custom.md").touch()
    assert docs_directory(tmp_path, "proposals") == "proposals"
    assert select_grouped(["decisions/records/2026-12/x.md", "packages/web/steering/y.md"])
    assert not select_grouped(["decisions/2026-12/x.md"])
    with pytest.raises(ConfigError, match=r"steering/x.*_archive/work/roadmap"):
        select_grouped(["steering/x", "_archive/work/roadmap/MS-x.md"])
