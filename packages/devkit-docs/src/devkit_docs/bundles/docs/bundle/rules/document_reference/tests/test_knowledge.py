"""Current sources resolve knowledge citations globally and preserve the written fragment on repair."""

from pathlib import Path

import pytest
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)
GLOSSARY = "docs/packages/game/reference/knowledge/sprites/glossary.md"
TERMS = "---\nid: KN-sprites\ntype: glossary\naliases: [KN-art]\n---\n## Pivot {#pivot}\n"
PAGE = "docs/reference/knowledge/design/KN-frame.md"
HEADER = "---\nid: KN-frame\ntype: concept\n---\n"


def test_alias_and_bracket_repair_keep_the_key_and_only_edit_parsed_spans(tmp_path: Path) -> None:
    files = {
        GLOSSARY: TERMS,
        PAGE: HEADER + "[KN-art#pivot] and [KN-sprites#pivot] and `KN-art#pivot`.\n<!-- [KN-art#pivot] -->\n",
        "docs/reference/background/art.md": "`KN-art#pivot` [KN-art#pivot]\n",
        "guides/art.md": "`KN-art#pivot`\n",
        "docs/reference/materials/raw.md": "---\nid: MAT-raw\n---\n[KN-art#pivot]\n",
        "specs/2026-01/20260102-old/spec.md": "---\nid: SPEC-old\nstatus: completed\n---\n`KN-art#gone`\n",
    }
    findings = check(RULE, tmp_path, files, fix=True)
    assert findings and all(finding.fixed for finding in findings)
    assert (tmp_path / PAGE).read_text() == (
        HEADER + "`KN-sprites#pivot` and `KN-sprites#pivot` and `KN-sprites#pivot`.\n<!-- [KN-art#pivot] -->\n"
    )
    assert (tmp_path / "docs/reference/background/art.md").read_text() == "`KN-sprites#pivot` [KN-art#pivot]\n"
    assert (tmp_path / "guides/art.md").read_text() == "`KN-sprites#pivot`\n"
    for path, text in files.items():
        if path.startswith(("docs/reference/materials/", "specs/")):
            assert (tmp_path / path).read_text() == text
    assert check(RULE, tmp_path, fix=True) == []


@pytest.mark.parametrize("source", [PAGE, "docs/reference/background/art.md", "guides/art.md"])
def test_missing_malformed_and_ambiguous_keys_at_the_source(tmp_path: Path, source: str) -> None:
    text = "`KN-sprites#gone`\n`KN-sprites#`\n`KN-sprites#Bad key`\n`KN-sprites#pivot`\n`KN-absent#pivot`\n"
    files = {
        GLOSSARY: TERMS + "## Duplicate {#pivot}\n",
        "docs/reference/knowledge/other/glossary.md": "---\nid: KN-other\ntype: glossary\n---\n## Gone {#gone}\n",
        source: (HEADER if source == PAGE else "") + text,
    }
    findings = check(RULE, tmp_path, files)
    start = 5 if source == PAGE else 1
    assert [(v.file, v.line) for v in findings] == [(source, line) for line in range(start, start + 5)]
    assert "KN-sprites#gone" in findings[0].message
    assert "Invalid entry key" in findings[1].message
    assert "Invalid entry key" in findings[2].message
    assert all(f"{GLOSSARY}:{line}" in findings[3].message for line in (6, 7))
    assert findings[4].message == "no document has the ID KN-absent"


def test_knowledge_related_and_evidence_resolve_only_to_their_own_kinds(tmp_path: Path) -> None:
    files = {
        GLOSSARY: TERMS,
        PAGE: HEADER.replace("type:", "related: [KN-sprites, MAT-input, KN-gone]\ntype:")
        + "Evidence: `MAT-absent` | p1 | v1 | 2026-12-28 | sprites only\n"
        + "Evidence: `KN-sprites` | p1 | v1 | 2026-12-28 | sprites only\n",
        "docs/reference/materials/raw.md": "---\nid: MAT-input\n---\n",
    }
    findings = check(RULE, tmp_path, files)
    assert [(v.file, v.line) for v in findings] == [(PAGE, 3), (PAGE, 3), (PAGE, 6), (PAGE, 7)]
    assert "related takes KN- IDs" in findings[0].message
    assert "KN-gone" in findings[1].message and "MAT-absent" in findings[2].message
    assert "material ID" in findings[3].message and "KN-sprites" in findings[3].message


def test_reserved_topic_is_exempt_but_package_is_not(tmp_path: Path) -> None:
    package = "docs/packages/materials/reference/knowledge/design/KN-frame.md"
    reserved = "docs/reference/knowledge/materials/KN-bad.md"
    files = {
        package: HEADER + "`KN-missing`\n",
        reserved: "---\nid: KN-bad\naliases: invalid\n---\n[KN-missing]\n",
    }
    [issue] = check(RULE, tmp_path, files, fix=True)
    assert issue.file == package
    assert (tmp_path / reserved).read_text() == files[reserved]
