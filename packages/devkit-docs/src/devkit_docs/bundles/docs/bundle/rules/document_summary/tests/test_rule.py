"""``RULE-document-summary``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules import Violation
from devkit_agt.features.rules.services.testing import check, load_rule

from devkit_docs.utils.text import foreign_letters

RULE = load_rule(__file__)


def _found(violations: list[Violation]) -> list[tuple[str, int, str]]:
    """``(file, line, message)`` of the violations that remain (not fixed)."""
    return [(v.file, v.line, v.message) for v in violations if not v.fixed]


def _doc(document_id: str, summary: str | None = None, status: str = "active", body: str = "") -> str:
    line = f"summary: {summary}\n" if summary is not None else ""
    return f"---\nid: {document_id}\ntitle: 제목\n{line}status: {status}\n---\n{body}"


@pytest.mark.parametrize(
    "path",
    [
        "docs/behavior/capabilities/core/CAP-CORE-a.md",
        "docs/behavior/usecases/core/UC-a.md",
        "docs/direction/decisions/2026-10/20261001-a.md",
        "docs/system/architecture/ARCH-03-context.md",
        "docs/work/proposals/PROP-a/proposal.md",
        "specs/2026-10/20261001-a/spec.md",
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#summary")
def test_required_kinds(tmp_path: Path, path: str) -> None:
    ids = {"capabilities": "CAP-CORE-a", "usecases": "UC-a", "decisions": "ADR-a", "architecture": "ARCH-03-context"}
    document_id = next((v for k, v in ids.items() if f"/{k}/" in path), "PROP-a" if "proposals" in path else "SPEC-a")
    assert _found(check(RULE, tmp_path, {path: _doc(document_id)})) == [(path, 1, f"{document_id} has no summary")]
    assert check(RULE, tmp_path, {path: _doc(document_id, "Ranks documents for a query by meaning.")}) == []


def test_only_valid_adaptive_specs_can_omit_the_summary(tmp_path: Path) -> None:
    path = "specs/2026-10/20261001-now/spec.md"
    text = "---\nid: SPEC-now\ntitle: Now\nstatus: paused\napproach: adaptive-dev\n---\n"
    assert check(RULE, tmp_path, {path: text}) == []
    for extra in ("workflow: null", "approach: other", "summary: null", "summary: 설명", "summary: " + "x" * 301):
        invalid = text.replace("status: paused", f"status: paused\n{extra}")
        if extra.startswith("approach:"):
            invalid = invalid.replace("approach: adaptive-dev\n", "")
        [finding] = check(RULE, tmp_path, {path: invalid})
        assert "summary" in finding.message
    files = {path: text, "specs/2026-10/20261001-now/decisions/gate.yaml": ""}
    assert _found(check(RULE, tmp_path, files)) == [(path, 1, "SPEC-now has no summary")]


def test_optional_kinds_and_skeletons(tmp_path: Path) -> None:
    files = {
        "specs/2026-10/20261001-a/spec.md": _doc("SPEC-a", body="<!-- devkit:skeleton -->\n"),
        "specs/2026-10/20261001-a/plan.md": _doc("PLAN-a"),
        "docs/reference/materials/MAT-a.md": _doc("MAT-a", "자료"),
        "docs/work/proposals/PROP-a/decisions/PADR-a.md": _doc("PADR-a"),
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.parametrize(
    ("summary", "message"),
    [
        ('""', "summary must be a non-empty string"),
        ("[a, b]", "summary must be a non-empty string"),
        ("문서를 의미로 검색한다", "summary must be English; it contains 문서를의미"),
        ("Search with カタカナ", "summary must be English; it contains カタナ"),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#summary")
def test_malformed_summaries(tmp_path: Path, summary: str, message: str) -> None:
    files = {"docs/behavior/capabilities/core/CAP-CORE-a.md": _doc("CAP-CORE-a", summary)}
    assert _found(check(RULE, tmp_path, files)) == [("docs/behavior/capabilities/core/CAP-CORE-a.md", 4, message)]


def test_latin_accents_digits_and_symbols_are_english_enough() -> None:
    assert foreign_letters("Café 2.0 — naïve `x`: 100% (v1) → résumé") == []


def test_length_limit(tmp_path: Path) -> None:
    files = {"docs/behavior/capabilities/core/CAP-CORE-a.md": _doc("CAP-CORE-a", "x" * 301)}
    assert [m for _, _, m in _found(check(RULE, tmp_path, files))] == [
        "summary has 301 characters; keep it to one or two sentences (300 at most)"
    ]


def test_history_and_targets(tmp_path: Path) -> None:
    files = {
        "specs/2026-10/20261001-done/spec.md": _doc("SPEC-done", status="completed"),
        "docs/behavior/capabilities/core/CAP-CORE-a.md": _doc("CAP-CORE-a"),
        "docs/behavior/capabilities/core/CAP-CORE-b.md": _doc("CAP-CORE-b"),
    }
    assert [f for f, _, _ in _found(check(RULE, tmp_path, files))] == [
        "docs/behavior/capabilities/core/CAP-CORE-a.md",
        "docs/behavior/capabilities/core/CAP-CORE-b.md",
    ]
    assert [
        f for f, _, _ in _found(check(RULE, tmp_path, targets=["docs/behavior/capabilities/core/CAP-CORE-b.md"]))
    ] == ["docs/behavior/capabilities/core/CAP-CORE-b.md"]


@pytest.mark.contract("CAP-DOCS-document-model#summary")
def test_milestone_summary_required_and_history_targeting(tmp_path: Path) -> None:
    from devkit_agt.features.rules.services.testing import check

    files = {
        "docs/work/roadmap/MS-a.md": "---\nid: MS-a\nstatus: active\n---\n",
        "docs/work/roadmap/MS-old.md": "---\nid: MS-old\nstatus: done\n---\n",
    }
    assert _found(check(RULE, tmp_path, files)) == [("docs/work/roadmap/MS-a.md", 1, "MS-a has no summary")]
    assert _found(check(RULE, tmp_path, targets=["docs/work/roadmap/MS-old.md"])) == [
        ("docs/work/roadmap/MS-old.md", 1, "MS-old has no summary")
    ]
