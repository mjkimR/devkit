"""The three-way classifier of ``settle-conflicts`` (``SPEC-handoff-conflict-resolution``)."""

from __future__ import annotations

import pytest

from devkit_spec.features.proposals.services.conflicts import SideState, decide, normalize, scan_reason, side_state

DECLARED = {"SPEC-a", "SPEC-b"}
PATH = "docs/work/proposals/PROP-x/proposal.md"
BASE = (
    "---\nid: PROP-x\nstatus: draft\ndepends_on:\n  - PROP-a\n---\n\n# [PROP-x] X\n\n"
    "After [PROP-a] and `PROP-b`; see `PADR-y`.\n\n```text\nPROP-a in code\n```\n"
)


def test_normalize_maps_declared_proposals_and_brackets_only_in_reference_positions() -> None:
    text = normalize(PATH, BASE, DECLARED)
    assert "  - SPEC-a\n" in text
    assert "After `SPEC-a` and `SPEC-b`; see `PADR-y`." in text
    assert "PROP-a in code" in text  # fenced code is no reference position
    assert "id: PROP-x" in text  # a declaration is no reference


def test_normalize_leaves_undeclared_proposals_and_reads_files_without_frontmatter() -> None:
    assert normalize("docs/x.md", "See [PROP-c] and [CAP-X-y].\n", DECLARED) == "See `PROP-c` and `CAP-X-y`.\n"


@pytest.mark.parametrize(
    ("side", "expected"),
    [
        (None, SideState.DELETED),
        (BASE, SideState.SAME),
        (BASE.replace("[PROP-a]", "`SPEC-a`").replace("  - PROP-a", "  - SPEC-a"), SideState.ID_ONLY),
        (BASE.replace("`PROP-b`", "[SPEC-b]"), SideState.ID_ONLY),
        (BASE.replace("`PADR-y`", "`ADR-y`"), SideState.CONTENT),
        (BASE.replace("[PROP-a]", "`SPEC-a` today"), SideState.CONTENT),
        (BASE.replace("PROP-a in code", "SPEC-a in code"), SideState.CONTENT),
        (BASE.replace("id: PROP-x", "id: ["), SideState.UNREADABLE),
    ],
)
def test_side_state(side: str | None, expected: SideState) -> None:
    data = side.encode() if side is not None else None
    assert side_state(PATH, BASE.encode(), data, DECLARED, same_mode=True) is expected


def test_side_state_unreadable_base_and_mode_change() -> None:
    assert side_state(PATH, b"caf\xe9\n", b"cafe\n", DECLARED, same_mode=True) is SideState.UNREADABLE
    assert side_state(PATH, BASE.encode(), BASE.encode(), DECLARED, same_mode=False) is SideState.CONTENT


@pytest.mark.parametrize(
    ("task", "base", "expected"),
    [
        (SideState.ID_ONLY, SideState.ID_ONLY, ("base", None)),
        (SideState.ID_ONLY, SideState.CONTENT, ("base", None)),
        (SideState.ID_ONLY, SideState.DELETED, ("base", None)),
        (SideState.DELETED, SideState.ID_ONLY, ("task", None)),
        (SideState.UNREADABLE, SideState.ID_ONLY, ("task", None)),
        (SideState.CONTENT, SideState.CONTENT, (None, "content")),
        (SideState.DELETED, SideState.CONTENT, (None, "content")),
        (SideState.UNREADABLE, SideState.CONTENT, (None, "unreadable")),
    ],
)
def test_decide(task: SideState, base: SideState, expected: tuple[str | None, str | None]) -> None:
    assert decide(task, base) == expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("docs/work/proposals/PROP-x/proposal.md", None),
        ("specs/2026-12/20261204-x/spec.md", None),
        ("specs/2026-01/20260101-old/feedback/FB-x.md", None),
        ("specs/2026-01/20260101-old/spec.md", "outside-scan"),
        ("docs/.hidden/x.md", "outside-scan"),
        ("packages/p/README.md", "outside-scan"),
        ("README.md", "outside-scan"),
        ("docs/x.txt", "not-markdown"),
    ],
)
def test_scan_reason(path: str, expected: str | None) -> None:
    assert scan_reason(path, {"specs/2026-01/20260101-old"}) == expected
