"""Exercise the deployed knowledge checks in this rule folder."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)
ROOT = "docs/reference/knowledge"


@pytest.mark.parametrize(
    "relative",
    [
        "KN-spin.md",
        "3d/extra/KN-spin.md",
        "3d/KN-spin-template.md",
        "3d/KN-spin_template.md",
        "3d/KN-2026-spin.md",
        "3d/KN-spin--test.md",
        "3d/notes.md",
        "Upper/KN-spin.md",
        "2026-spin/KN-spin.md",
        "materials/glossary.md",
    ],
)
def test_bad_path_even_without_an_index_entry(tmp_path: Path, relative: str) -> None:
    path = f"{ROOT}/{relative}"
    [finding] = check(RULE, tmp_path, {path: "# Example\n"}, fix=True)
    assert finding.file == path and "knowledge path" in finding.message and not finding.fixable
    assert "glossary.md" in finding.remediation and "KN-<slug>.md" in finding.remediation


@pytest.mark.parametrize(
    ("path", "declared"),
    [
        (f"{ROOT}/3d/KN-spin.md", "KN-other"),
        (f"{ROOT}/3d/glossary.md", "KN-001"),
        (f"{ROOT}/3d/glossary.md", "ADR-example"),
        ("docs/reference/KN-spin.md", "KN-spin"),
        ("docs/packages/missing/reference/knowledge/3d/KN-spin.md", "KN-spin"),
    ],
)
def test_bad_identity_or_root_stays_unfixed(tmp_path: Path, path: str, declared: str) -> None:
    text = f"---\nid: {declared}\n---\n"
    [finding] = check(RULE, tmp_path, {path: text}, fix=True)
    assert finding.file == path and not finding.fixable
    assert (tmp_path / path).read_text(encoding="utf-8") == text


def test_each_bad_or_duplicate_key_reports_its_heading(tmp_path: Path) -> None:
    path = f"{ROOT}/3d/glossary.md"
    text = """---
id: KN-3d
type: glossary
---
## One {#pivot}
## Missing
## Bad {#22-axis}
## Bad {#Pivot}
## Two {#pivot}
## Good {#3d-axis}
~~~
## Example {#3d-axis}
~~~
<!--
## Example {#3d-axis}
-->
"""
    findings = check(RULE, tmp_path, {path: text})
    assert [finding.line for finding in findings] == [5, 6, 7, 8, 9]
    assert [finding.line for finding in findings if "Duplicate" in finding.message] == [5, 9]
