"""The remark model: ID grammar, area directory, parse and render (``CAP-DOCS-volatile-remarks``)."""

from __future__ import annotations

import datetime as dt
from dataclasses import replace

import pytest

from devkit_docs.features.remarks.models.remark import (
    KINDS,
    PROMOTION_THRESHOLD,
    SIGNALS,
    Anchor,
    RemarkFormatError,
    RemarkView,
    Signal,
    area_directory,
    conflict_lines,
    is_remark_id,
    new_remark_id,
    parse_remark,
    remark_slug,
    render_remark,
)

CONTRACT = "CAP-DOCS-volatile-remarks"
ID = "20261209T101112Z-0a1b2c3d-win-runner"
PATH = f"docs/packages/pkg/remarks/alpha/{ID}.md"
DIGEST = "sha256:" + "0" * 64
TEXT = (
    "---\n"
    "kind: unverified\n"
    "targets:\n"
    "  - CAP-X-alpha\n"
    "  - CAP-X-alpha#first\n"
    "anchors:\n"
    "  - path: src/a.py\n"
    f"    digest: {DIGEST}\n"
    "valid_while: the runner is pinned\n"
    "tracked_by: FB-x\n"
    "renewals: 2\n"
    "created_at: 2026-12-09\n"
    "owner:\n"
    "  name: someone\n"
    "---\n"
    "Not run on Windows.\r\n"
)


def test_constants() -> None:
    assert KINDS == ("caveat", "unverified", "diagnostic", "boundary")
    assert SIGNALS == ("drifted", "target-settled", "issue-closed", "unresolved", "area-unknown", "promotion-candidate")
    assert PROMOTION_THRESHOLD == 3


@pytest.mark.contract(f"{CONTRACT}#remark-identity")
def test_remark_id_grammar() -> None:
    assert is_remark_id(ID) and remark_slug(ID) == "win-runner"
    for bad in (
        "20261209T101112-0a1b2c3d-x",
        "20261209T101112Z-0A1B2C3D-x",
        "20261209T101112Z-0a1b2c-x",
        "x",
        ID + "-",
    ):
        assert not is_remark_id(bad) and remark_slug(bad) is None
    stamp = dt.datetime(2026, 12, 9, 19, 11, 12, tzinfo=dt.timezone(dt.timedelta(hours=9)))
    assert new_remark_id(stamp, "0a1b2c3d", "win-runner") == ID


@pytest.mark.contract(f"{CONTRACT}#remark-location")
def test_area_directory() -> None:
    assert area_directory(" Alpha ") == "alpha" and area_directory("a.b_c-d") == "a.b_c-d"
    for bad in ("a/b", ".", "..", "", "a b", "älpha"):
        assert area_directory(bad) is None


@pytest.mark.contract(f"{CONTRACT}#remark-fields")
def test_parse_reads_every_field() -> None:
    remark = parse_remark(PATH, TEXT, "pkg")
    assert (remark.id, remark.area, remark.kind, remark.namespace) == (ID, "alpha", "unverified", "pkg")
    assert remark.targets == ("CAP-X-alpha", "CAP-X-alpha#first")
    assert remark.anchors == (Anchor("src/a.py", DIGEST),)
    assert (remark.valid_while, remark.tracked_by, remark.renewals, remark.created_at) == (
        "the runner is pinned",
        "FB-x",
        2,
        "2026-12-09",
    )
    assert remark.body == "Not run on Windows.\r\n" and remark.docs_root == "docs/packages/pkg"
    assert remark.extra == (("owner", {"name": "someone"}),)


@pytest.mark.contract(f"{CONTRACT}#remark-fields")
def test_render_round_trips_in_field_order() -> None:
    remark = parse_remark(PATH, TEXT, "pkg")
    assert render_remark(remark) == TEXT
    bare = replace(remark, anchors=(), valid_while=None, tracked_by=None, extra=(), body="B.\n")
    rendered = render_remark(bare)
    assert "anchors: []\n" in rendered and "valid_while" not in rendered and "tracked_by" not in rendered
    assert parse_remark(PATH, rendered, "pkg") == bare


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("no frontmatter\n", "no frontmatter"),
        ("---\nkind: [\n---\n", "does not parse"),
        (TEXT.replace("kind: unverified\n", ""), "missing kind"),
        (TEXT.replace("kind: unverified", "kind: other"), "kind"),
        (TEXT.replace("---\nkind", "---\nid: CAP-X-ghost\nkind"), "declares id"),
        (TEXT.replace("---\nkind", "---\nreconcile_id: REC-x\nkind"), "declares reconcile_id"),
        (TEXT.replace("renewals: 2", "renewals: true"), "renewals"),
        (TEXT.replace("renewals: 2", "renewals: -1"), "renewals"),
        (TEXT.replace("created_at: 2026-12-09", "created_at: 2026-12-09T10:00:00"), "created_at"),
        (TEXT.replace("created_at: 2026-12-09", "created_at: soon"), "created_at"),
        (TEXT.replace("  - CAP-X-alpha\n  - CAP-X-alpha#first\n", "  - not-an-id\n"), "targets"),
        (TEXT.replace("targets:\n  - CAP-X-alpha\n  - CAP-X-alpha#first\n", "targets: []\n"), "targets"),
        (TEXT.replace(DIGEST, "md5:00"), "digest"),
        (TEXT.replace("tracked_by: FB-x", "tracked_by: CAP-X-alpha#first"), "tracked_by"),
        (TEXT + "=======\n>>>>>>> branch\n", "merge-conflict"),
        (TEXT.replace("path: src/a.py", 'path: "src/a\\0.py"'), "control characters"),
        (TEXT.replace("path: src/a.py", 'path: "src/\\x7fa.py"'), "control characters"),
        (TEXT.replace("Not run", "<<<<<<< HEAD\nNot run"), "merge-conflict"),
    ],
)
@pytest.mark.contract(f"{CONTRACT}#remark-reads")
def test_parse_refuses_invalid_remarks(text: str, reason: str) -> None:
    with pytest.raises(RemarkFormatError, match=reason):
        parse_remark(PATH, text, "pkg")


def test_parse_refuses_a_stem_off_the_grammar() -> None:
    with pytest.raises(RemarkFormatError, match="grammar"):
        parse_remark("docs/remarks/alpha/notes.md", TEXT, "global")


def test_conflict_lines() -> None:
    assert conflict_lines("a\n<<<<<<< HEAD\n=======\r\n>>>>>>> b\n========\n") == [2, 3, 4]
    assert conflict_lines("Title\n=======\n") == []
    assert conflict_lines("=======\n>>>>>>> b\n") == [1, 2]


@pytest.mark.contract(f"{CONTRACT}#remark-reads")
def test_parse_accepts_a_setext_heading_body() -> None:
    text = TEXT.replace("Not run on Windows.\r\n", "Heading\n=======\nNot run on Windows.\n")
    assert parse_remark(PATH, text, "pkg").body == "Heading\n=======\nNot run on Windows.\n"


def test_view_to_dict_key_order() -> None:
    remark = parse_remark(PATH, TEXT, "pkg")
    view = RemarkView(remark, (Signal("drifted", "anchor src/a.py changed", "Renew"),))
    assert list(view.to_dict()) == [
        "id",
        "area",
        "kind",
        "targets",
        "anchors",
        "signals",
        "renewals",
        "valid_while",
        "tracked_by",
        "path",
    ]
    assert view.to_dict()["signals"] == ["drifted"]
    assert view.to_dict()["anchors"] == [{"path": "src/a.py", "digest": DIGEST}]
