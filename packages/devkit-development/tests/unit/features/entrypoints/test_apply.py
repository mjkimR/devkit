from __future__ import annotations

import pytest

from devkit_spec.features.entrypoints import collapse, set_entrypoints


@pytest.mark.parametrize(
    ("before", "after"),
    [
        (
            "---\nid: A\nentrypoints:\n  - a\n# note\n\n  - c\n# next\n\nstatus: x\n---\n",
            "---\nid: A\nentrypoints:\n  - src/a\n# next\n\nstatus: x\n---\n",
        ),
        (
            "---\nid: A\nentrypoints:\n- a\n# note\n- c\n---\n",
            "---\nid: A\nentrypoints:\n  - src/a\n---\n",
        ),
        (
            "---\nid: A\nentrypoints: []\nusecases: []\n---\nbody\n",
            "---\nid: A\nentrypoints:\n  - src/a\nusecases: []\n---\nbody\n",
        ),
        (
            "---\nid: A\nentrypoints:\n  - old/\n  - older/\nstatus: x\n---\n",
            "---\nid: A\nentrypoints:\n  - src/a\nstatus: x\n---\n",
        ),
        (
            "---\nid: A\nentrypoints:\n- old/\n- older/\nstatus: x\n---\n",
            "---\nid: A\nentrypoints:\n  - src/a\nstatus: x\n---\n",
        ),
        (
            "---\nid: A\nentrypoints: [old/,\n  older/]\nstatus: x\n---\n",
            "---\nid: A\nentrypoints:\n  - src/a\nstatus: x\n---\n",
        ),
        (
            "---\nid: A\ncreated_at: 2026-01-01\n---\n",
            "---\nid: A\nentrypoints:\n  - src/a\ncreated_at: 2026-01-01\n---\n",
        ),
        (
            "---\nid: A\ncreated_at: 2026-01-01\nusecases: []\nentrypoints:\n  - old/\n---\n",
            "---\nid: A\ncreated_at: 2026-01-01\nusecases: []\nentrypoints:\n  - src/a\n---\n",
        ),
        ("---\nid: A\nstatus: x\n---\n\n# T\n", "---\nid: A\nstatus: x\nentrypoints:\n  - src/a\n---\n\n# T\n"),
        (
            "---\r\nid: A\r\nstatus: x\r\n---\r\nbody\r\n",
            "---\r\nid: A\r\nstatus: x\r\nentrypoints:\r\n  - src/a\r\n---\r\nbody\r\n",
        ),
        ("---\n---\nbody\n", "---\nentrypoints:\n  - src/a\n---\nbody\n"),
    ],
)
def test_set_entrypoints(before: str, after: str) -> None:
    assert set_entrypoints(before, ["src/a"]) == after


def test_set_entrypoints_quotes_dedupes_and_empties() -> None:
    assert set_entrypoints("---\nid: A\n---\n", ["src/space dir/", "src/space dir/", "yes"]) == (
        "---\nid: A\nentrypoints:\n  - src/space dir/\n  - 'yes'\n---\n"
    )
    assert set_entrypoints("---\nid: A\nentrypoints:\n  - a\n---\n", []) == "---\nid: A\nentrypoints: []\n---\n"
    with pytest.raises(ValueError):
        set_entrypoints("no frontmatter", ["x"])


def test_collapse() -> None:
    assert collapse(["src/"], ["cli/workflow/", "cli/workflow/a.go", "src/b.go"]) == ["cli/workflow/"]
    assert collapse([], ["src/b.go"]) == ["src/b.go"]
