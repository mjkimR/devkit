"""Grouped path grammar and live ownership."""

from devkit_dist.base.docs_layout import grouped_path, previous_path

from devkit_docs.base.layout import anchor_of, is_proposal_anchor
from devkit_docs.features.documents import is_document_path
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


def test_old_anchors_and_archives_are_not_live() -> None:
    assert not is_proposal_anchor("docs/proposals/PROP-example.md")
    assert anchor_of("docs/proposals/PROP-example/proposal.md") is None
    assert archive_counterpart("docs/_archive/roadmap/MS-example.md") is None
    assert not is_document_path("docs/work/roadmap/_archive/MS-example.md")
