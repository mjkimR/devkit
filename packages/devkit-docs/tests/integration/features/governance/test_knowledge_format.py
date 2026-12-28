"""Exercise knowledge templates and exemptions through the three format rules together."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules.services.testing import check, write_files
from docs_support.bundle_text import raw

from devkit_docs.features.governance.usecases.document_summary import DocumentSummaryRule
from devkit_docs.features.governance.usecases.id_convention import IdConventionRule
from devkit_docs.features.governance.usecases.spec_format import SpecFormatRule

_CONFIG = {".devkit/config.toml": '[[tool.docs.namespaces]]\nname = "materials"\npath = "packages/materials"\n'}
_GLOBAL = "docs/reference/knowledge"
_PACKAGE = "docs/packages/materials/reference/knowledge"


def _template(template: str, slug: str) -> str:
    return (
        raw(f"templates/{template}.md")
        .replace("KN-<slug>", f"KN-{slug}")
        .replace("<key>", "pivot")
        .replace("<English name>", "Pivot")
        .replace("<Translated spelling, if any>", "피벗")
        .replace("<YYYY-MM-DD>", "2024-02-29")
        .replace("`MAT-<slug>`", "https://example.org/guide")
    )


def test_both_templates_under_both_roots_preserve_their_evidence(tmp_path: Path) -> None:
    files = dict(_CONFIG)
    for root, slug in ((_GLOBAL, "animation"), (_PACKAGE, "equipment")):
        files[f"{root}/{slug}/glossary.md"] = _template("knowledge-glossary", f"{slug}-terms")
        files[f"{root}/{slug}/KN-{slug}.md"] = _template("knowledge", slug)
    write_files(tmp_path, files)
    for rule in (IdConventionRule(), SpecFormatRule(), DocumentSummaryRule()):
        assert check(rule, tmp_path, fix=True) == []
    assert {path: (tmp_path / path).read_text(encoding="utf-8") for path in files} == files


@pytest.mark.parametrize("root", [_GLOBAL, _PACKAGE])
def test_reserved_topic_gets_only_a_path_error(tmp_path: Path, root: str) -> None:
    path = f"{root}/materials/glossary.md"
    text = "---\nid: KN-broken\nsummary: 설명\n---\n## Missing key\nADR-0001\n"
    files = {
        **_CONFIG,
        path: text,
        "docs/reference/materials/note.md": text,
        "docs/packages/materials/reference/materials/note.md": text,
    }
    [finding] = check(IdConventionRule(), tmp_path, files, fix=True)
    assert finding.file == path and "knowledge path" in finding.message and not finding.fixable
    assert check(SpecFormatRule(), tmp_path, fix=True) == []
    assert check(DocumentSummaryRule(), tmp_path) == []


@pytest.mark.parametrize("root", [_GLOBAL, _PACKAGE])
def test_missing_identity_stays_unfixed_and_does_not_hide_bad_keys(tmp_path: Path, root: str) -> None:
    path = f"{root}/motion/glossary.md"
    text = "---\ntype: glossary\n---\n## Missing key\n"
    findings = check(IdConventionRule(), tmp_path, {**_CONFIG, path: text}, fix=True)
    assert {finding.line for finding in findings} == {1, 4}
    findings = check(SpecFormatRule(), tmp_path, fix=True)
    assert any("'id'" in finding.message for finding in findings)
    assert not any(finding.fixable for finding in findings)
    assert (tmp_path / path).read_text(encoding="utf-8") == text


def test_scope_does_not_hide_duplicate_owners_or_rewrite_the_other_file(tmp_path: Path) -> None:
    source = f"{_GLOBAL}/animation/glossary.md"
    other = f"{_PACKAGE}/equipment/KN-pivot.md"
    files = {**_CONFIG, source: _template("knowledge-glossary", "pivot"), other: _template("knowledge", "pivot")}
    both = check(IdConventionRule(), tmp_path, files)
    assert {finding.file for finding in both} == {source, other}
    [selected] = check(IdConventionRule(), tmp_path, targets=[source], fix=True)
    assert selected.file == source and other in selected.message
    assert (tmp_path / other).read_text(encoding="utf-8") == files[other]


def test_misplaced_knowledge_cannot_be_fixed_into_another_kind(tmp_path: Path) -> None:
    path = "docs/behavior/usecases/animation/UC-pivot.md"
    text = _template("knowledge", "pivot")
    [finding] = check(IdConventionRule(), tmp_path, {path: text}, fix=True)
    assert "knowledge path" in finding.message and not finding.fixable
    assert check(SpecFormatRule(), tmp_path, fix=True) == []
    assert (tmp_path / path).read_text(encoding="utf-8") == text
