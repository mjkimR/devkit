"""Fixture projects for the contract marker plugin and ``devkit docs evidence`` tests.

Rule IDs here are fixture IDs: CAP-A-x (rules ``first`` and ``second``, alias CAP-A-old) and CAP-B-y (rule
``only``).
"""

from __future__ import annotations

import textwrap
from pathlib import Path

CAP_A = textwrap.dedent(
    """\
    ---
    id: CAP-A-x
    title: X
    summary: Fixture capability X.
    area: alpha
    status: active
    aliases:
      - CAP-A-old
    ---

    # [CAP-A-x] X

    ## 3. Rules

    1. **First**: the first rule.
    2. **Second**: the second rule.
    """
)

CAP_B = textwrap.dedent(
    """\
    ---
    id: CAP-B-y
    title: Y
    summary: Fixture capability Y.
    area: beta
    status: active
    ---

    # [CAP-B-y] Y

    ## 3. Rules

    1. **Only**: the only rule.
    """
)


def write_project(root: Path, *, capabilities: bool = True) -> Path:
    """Make ``root`` a devkit project (``.devkit/``) holding the fixture capabilities unless ``capabilities`` is
    false."""
    (root / ".devkit").mkdir(parents=True, exist_ok=True)
    if capabilities:
        for area, name, text in (("a", "CAP-A-x", CAP_A), ("b", "CAP-B-y", CAP_B)):
            target = root / "docs" / "capabilities" / area / f"{name}.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
    return root


def write_file(root: Path, relative: str, text: str) -> Path:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(textwrap.dedent(text), encoding="utf-8")
    return target
