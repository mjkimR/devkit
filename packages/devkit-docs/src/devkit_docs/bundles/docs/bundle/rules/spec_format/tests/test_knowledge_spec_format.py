"""Exercise the deployed knowledge checks in this rule folder."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)
ROOT = "docs/reference/knowledge/animation"
GLOSSARY = f"{ROOT}/glossary.md"
PAGE = f"{ROOT}/KN-pivot.md"
HEADER = """---
id: KN-pivot
type: glossary
title: Pivot
summary: "Defines pivot for sprite placement."
when: [Placing a sprite]
---
# [KN-pivot] Pivot
"""
ENTRY = """## Pivot {#pivot}
Definition: Point of rotation.
Equivalent: 피벗
When: Rotating a sprite.
Terms: Axis point
"""
ROW = "Evidence: `MAT-guide` | Mount | unversioned | 2024-02-29 | Bench only\n"


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("type: glossary", "type: case", "type"),
        ("title: Pivot", "title: 피벗", "title"),
        ("when: [Placing a sprite]", "", "when"),
        ("[Placing a sprite]", "[]", "when"),
        ("[Placing a sprite]", "[' ']", "when"),
        ("[Placing a sprite]", "[Placing, 42]", "when"),
        ("[Placing a sprite]", "[회전]", "when"),
        ("title: Pivot", "title: Pivot\nterms: text", "terms"),
        ("title: Pivot", "title: Pivot\nterms: [Point, '']", "terms"),
        ("title: Pivot", "title: Pivot\nterms: [피벗]", "terms"),
        ("title: Pivot", "title: Pivot\nnotes: {examples: [回転]}", "notes"),
        ("title: Pivot", "title: Pivot\nstatus: active", "status"),
        ("title: Pivot", "title: Pivot\nentrypoints: []", "entrypoints"),
        ("title: Pivot", "title: Pivot\narea: animation", "area"),
        ("# [KN-pivot] Pivot", "# [KN-pivot] Other", "H1"),
        ("# [KN-pivot] Pivot", "# Pivot", "H1"),
        ("## Pivot", "## 피벗", "name"),
        ("Point of rotation.", "회전", "Definition"),
        ("When: Rotating a sprite.", "", "When"),
        ("When: Rotating a sprite.", "When: ", "When"),
        ("Terms: Axis point", "Terms: 피벗", "Terms"),
        ("Terms: Axis point", "Definition: Another.", "Definition"),
    ],
)
def test_header_and_entry_errors_are_not_fixed(tmp_path: Path, old: str, new: str, field: str) -> None:
    text = (HEADER + ENTRY + ROW).replace(old, new)
    findings = check(RULE, tmp_path, {GLOSSARY: text}, fix=True)
    assert any(field in finding.message for finding in findings)
    assert all(not finding.fixable for finding in findings)
    assert (tmp_path / GLOSSARY).read_text(encoding="utf-8") == text


@pytest.mark.parametrize(
    "bad",
    [
        "MAT-guide | p | v | 2024-01-01 | limit",
        "`KN-guide` | p | v | 2024-01-01 | limit",
        "http:///path | p | v | 2024-01-01 | limit",
        "http://[invalid | p | v | 2024-01-01 | limit",
        "https://example.org:abc/a | p | v | 2024-01-01 | limit",
        "https://example.org:100000/a | p | v | 2024-01-01 | limit",
        "ftp://example.org | p | v | 2024-01-01 | limit",
        "https://example.org | p | v | 2023-02-29 | limit",
        "https://example.org | p | v | 20240229 | limit",
        "https://example.org | p | v | 2024-02-29 | ",
        "https://example.org | p | v | 2024-02-29 | x | y",
        "https://example.org | p | | 2024-02-29 | limit",
    ],
)
def test_a_valid_row_never_masks_a_bad_one(tmp_path: Path, bad: str) -> None:
    text = HEADER + ENTRY + ROW + f"Evidence: {bad}\n"
    [finding] = check(RULE, tmp_path, {GLOSSARY: text})
    assert finding.line == len(text.splitlines()) and "Evidence" in finding.message


@pytest.mark.parametrize("page_type", ["concept", "method", "pattern", "standard", "case"])
def test_each_page_type_accepts_revisions_and_local_body_text(tmp_path: Path, page_type: str) -> None:
    header = HEADER.replace("type: glossary", f"type: {page_type}")
    first = "Subtract the offset.\n" + ROW.replace("unversioned", "1")
    second = "좌표를 그대로 사용한다.\n" + ROW.replace("unversioned", "2").replace("Bench only", "Frame input")
    assert check(RULE, tmp_path, {PAGE: header + first + second}) == []
    [finding] = check(RULE, tmp_path, {PAGE: header + "~~~\n" + ROW + "~~~\n"})
    assert "Evidence" in finding.message


def test_entry_evidence_stays_with_its_own_key(tmp_path: Path) -> None:
    text = HEADER + ENTRY + "Terms: Pivot point\nWhen: Aligning frames.\n" + ROW
    second = ENTRY.replace("pivot", "origin") + "<!--\n" + ROW + "-->\n"
    [finding] = check(RULE, tmp_path, {GLOSSARY: text + second})
    assert finding.line == len(text.splitlines()) + 1 and "Evidence" in finding.message
    [finding] = check(RULE, tmp_path, {GLOSSARY: HEADER + "~~~\n" + ENTRY + ROW + "~~~\n"})
    assert "at least one entry" in finding.message


def test_evidence_accepts_a_valid_explicit_port(tmp_path: Path) -> None:
    text = HEADER + ENTRY + ROW.replace("`MAT-guide`", "https://example.org:8443/a")
    assert check(RULE, tmp_path, {GLOSSARY: text}) == []
