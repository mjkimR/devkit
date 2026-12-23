from __future__ import annotations

from devkit_spec.features.entrypoints import Pair, State
from devkit_spec.features.entrypoints.cli.commands import _candidates


def test_candidates_group_each_document_by_state() -> None:
    pairs = [
        Pair("CAP-A", "a.md", "src/a", State.NEW, True, "SPEC-x", 1),
        Pair("CAP-A", "a.md", "src/a/b.py", State.NEW, True, "SPEC-x", 1, folded_into="src/a"),
        Pair("CAP-A", "a.md", "src/gone.py", State.NEW, False, "SPEC-x", 2),
        Pair("CAP-A", "a.md", "src/old", State.DECLARED, True, "SPEC-x", 2),
        Pair("UC-b", "b.md", "src/a", State.NEW, True, "SPEC-x", 1),
    ]
    assert _candidates(pairs) == [
        (
            "CAP-A",
            "a.md",
            {"new": ["src/a"], "missing": ["src/gone.py"], "folded": ["src/a/b.py"], "declared": ["src/old"]},
        ),
        ("UC-b", "b.md", {"new": ["src/a"], "missing": [], "folded": [], "declared": []}),
    ]
