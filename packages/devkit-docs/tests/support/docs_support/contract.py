"""Fixture projects for the contract marker plugin and ``devkit docs evidence`` tests.

Rule IDs here are fixture IDs: CAP-A-x (rules ``first`` and ``second``, alias CAP-A-old) and CAP-B-y (rule
``only``). ``write_status_project`` adds CAP-S-z (alias CAP-S-old) for rule status and ``devkit docs show``: rules
``planned`` (``[planned]``, citing ADR-a, PADR-b, the unresolved ADR-gone, the superseded ADR-c and ADR-a again, with an
``Entrypoints:`` line), ``partial``, ``covered``, ``bare`` and ``wide`` (invalid entrypoints and a fenced
lookalike), the documents ADR-a, ADR-c, PROP-x and PADR-b and the file ``src/z.py``.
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
            target = root / "docs" / "behavior/capabilities" / area / f"{name}.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
    return root


def write_file(root: Path, relative: str, text: str) -> Path:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(textwrap.dedent(text), encoding="utf-8")
    return target


CAP_S = textwrap.dedent(
    """\
    ---
    id: CAP-S-z
    title: Z
    summary: Fixture capability Z.
    area: gamma
    status: active
    aliases:
      - CAP-S-old
    entrypoints:
      - src/z.py
    ---

    # [CAP-S-z] Z

    ## 3. Rules

    1. **Planned**: [planned] the planned rule follows `ADR-a`, `PADR-b`, `ADR-gone`, `ADR-c` and `ADR-a`.
       Entrypoints: `src/z.py`
    2. **Partial**: [partial] the partial rule.
    3. **Covered**: the covered rule.
    4. **Bare**: the bare rule.
    5. **Wide**: the rule with bad entrypoints.
       Entrypoints: `src/z.py`, `src`, `missing.py`, `/abs.py`, `src/*.py`

       ```text
       Entrypoints: `src/fenced.py`
       ```
    """
)

STATUS_FILES = {
    "docs/behavior/capabilities/s/CAP-S-z.md": CAP_S,
    "docs/direction/decisions/ADR-a.md": "---\nid: ADR-a\nstatus: accepted\n---\n# [ADR-a] A\n",
    "docs/direction/decisions/ADR-c.md": "---\nid: ADR-c\nstatus: superseded\n---\n# [ADR-c] C\n",
    "docs/work/proposals/PROP-x/proposal.md": "---\nid: PROP-x\nstatus: accepted\n---\n# [PROP-x] X\n",
    "docs/work/proposals/PROP-x/decisions/PADR-b.md": "---\nid: PADR-b\nstatus: accepted\n---\n# B\n",
    "src/z.py": "",
}


def write_status_project(root: Path) -> Path:
    """``write_project`` with the rule status fixtures of ``STATUS_FILES`` added."""
    write_project(root)
    for relative, text in STATUS_FILES.items():
        write_file(root, relative, text)
    return root
