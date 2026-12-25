from __future__ import annotations

from dataclasses import replace

import pytest
from devkit_docs.base.errors import EntrypointsPathError

from devkit_spec.features.entrypoints import (
    aggregate,
    classify_boundary,
    exclude,
    feedback_file,
    select,
    unmatched_selectors,
)
from devkit_spec.features.entrypoints.models.derive import Pair, State


def _pair(code: str, spec: str, **fields: object) -> Pair:
    base = Pair(
        doc="D", doc_path="docs/behavior/capabilities/x/D.md", code=code, state=State.NEW, exists=True, spec=spec
    )
    return replace(base, **fields)


@pytest.mark.parametrize(
    ("raw", "reason"),
    [
        ("", "not-a-path"),
        ("N/A", "not-a-path"),
        ("None", "not-a-path"),
        (".", "excluded-tree"),
        ("docs", "excluded-tree"),
        ("specs/2026-10/20261001-x/feedback/y.md", "excluded-tree"),  # never an entrypoint, only a scope path
    ],
)
@pytest.mark.contract("CAP-TRACE-code-entrypoints#skipped-entries")
def test_classify_boundary_skips(raw: str, reason: str) -> None:
    assert classify_boundary(raw) == (None, reason)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("specs/2026-10/20261001-x/feedback/y.md", True),
        ("specs/x/feedback/nested.md", True),
        ("specs/2026-10/20261001-x/feedback", False),
        ("specs/2026-10/20261001-x/feedback/y.txt", False),
        ("specs/2026-10/20261001-x/spec.md", False),
        ("specs/feedback/y.md", False),
        ("docs/x/feedback/y.md", False),
        ("src/specs/x/feedback/y.md", False),
    ],
)
def test_feedback_file(code: str, expected: bool) -> None:
    assert feedback_file(code) is expected


@pytest.mark.contract("CAP-TRACE-code-entrypoints#all")
def test_aggregate_counts_specs_and_min_count() -> None:
    first = [_pair("src/a", "SPEC-1", task=1), _pair("src/a/x.go", "SPEC-1", folded_into="src/a")]
    second = [_pair("src/a", "SPEC-2", task=3), _pair("src/b", "SPEC-2")]
    merged = aggregate([first, second], 1)
    assert [(pair.code, pair.count, pair.specs, pair.spec, pair.task) for pair in merged] == [
        ("src/a", 2, ("SPEC-1", "SPEC-2"), None, None),
        ("src/b", 1, ("SPEC-2",), None, None),
    ]
    assert [pair.code for pair in aggregate([first, second], 2)] == ["src/a"]
    assert merged[0].to_dict() == {
        "doc": "D",
        "doc_path": "docs/behavior/capabilities/x/D.md",
        "code": "src/a",
        "count": 2,
        "specs": ["SPEC-1", "SPEC-2"],
        "state": "new",
        "exists": True,
    }


@pytest.mark.contract("CAP-TRACE-code-entrypoints#exclude-path")
def test_exclude_and_select() -> None:
    pairs = [
        _pair("AGENTS.md", "S"),
        _pair("cli/workflow/a.go", "S"),
        _pair("cli/workflow/a_test.go", "S"),
        _pair("template/x", "S"),
    ]
    kept, skipped = exclude(pairs, ["AGENTS.md", "cli/workflow/a_test.go"])
    assert [pair.code for pair in kept] == ["cli/workflow/a.go", "template/x"]
    assert [(item.value, str(item.reason), str(item.kind)) for item in skipped] == [
        ("AGENTS.md", "excluded", "boundary"),
        ("cli/workflow/a_test.go", "excluded", "boundary"),
    ]
    assert len(select(pairs, ["cli/workflow/"])) == 2
    assert len(select(pairs, [])) == 4
    with pytest.raises(EntrypointsPathError):
        exclude(pairs, ["../x"])
    with pytest.raises(EntrypointsPathError):
        select(pairs, ["src/*"])


def test_unmatched_selectors() -> None:
    pairs = [_pair("src/pkg/a.go", "S"), _pair("other", "S", doc_path="docs/behavior/usecases/x/U.md")]
    assert unmatched_selectors(pairs, []) == []
    assert unmatched_selectors(pairs, ["src", "src/pkg/a.go", "other/", "nowhere", "nowhere"]) == ["nowhere"]
    assert unmatched_selectors(pairs, ["other"], {"docs/behavior/capabilities/x/D.md"}) == ["other"]
    with pytest.raises(EntrypointsPathError):
        unmatched_selectors(pairs, ["../x"])
