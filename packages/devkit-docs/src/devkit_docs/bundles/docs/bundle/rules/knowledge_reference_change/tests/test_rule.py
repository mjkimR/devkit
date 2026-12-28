"""Verify before-side evidence on staged changes, including deletion-only selections."""

from __future__ import annotations

import os
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest
from devkit_agt.features.rules import RawSettings, RuleContext, evaluate_rules, git_snapshot, materialize_snapshot
from devkit_agt.features.rules.services.changes import file_change, refresh_context_changes
from devkit_agt.features.rules.services.testing import check, load_rule, write_files

from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule

RULE = load_rule(__file__)
DOCUMENTS = DocumentReferenceRule()
GLOSSARY = "docs/packages/game/reference/knowledge/sprites/glossary.md"
TERMS = (
    "---\nid: KN-sprites\ntype: glossary\naliases:\n  - KN-frame\n  - KN-art\n---\n"
    "## Pivot {#pivot}\nDefinition: Origin.\n## Scale {#scale}\n"
)
MATERIAL = "docs/reference/materials/raw.md"
RAW = "---\nid: MAT-original\n---\nEvidence text.\n"
PAGE = "docs/reference/knowledge/rendering/KN-transform.md"
HEADER = "---\nid: KN-transform\ntype: method\n---\n"
QUICK = "notes/tools.md"
BACKGROUND = "docs/reference/background/art.md"
SETTINGS = {DOCUMENTS.id: RawSettings({"quick_references": ["notes/*.md"]})}


def _staged(root: Path, destination: Path) -> RuleContext:
    snapshot = git_snapshot(root, staged=True)
    materialize_snapshot(snapshot, destination)
    ctx = RuleContext(
        workspace_root=destination,
        changed_files=list(snapshot.changed),
        snapshot=snapshot,
        rule_settings=SETTINGS,
    )
    refresh_context_changes(ctx)
    return ctx


@pytest.mark.parametrize(
    ("declaration", "old", "new", "line", "source", "citation", "source_line", "address"),
    [
        (GLOSSARY, TERMS, TERMS.replace("pivot", "origin"), 8, QUICK, "See `KN-sprites#pivot`.", 1, "KN-sprites#pivot"),
        (GLOSSARY, TERMS, TERMS.replace("aliases:", "terms:"), 4, QUICK, "`KN-art`", 1, "KN-art"),
        (GLOSSARY, TERMS, TERMS.replace("aliases:", "terms:"), 4, QUICK, "`KN-art#pivot`", 1, "KN-art#pivot"),
        (
            MATERIAL,
            RAW,
            RAW.removeprefix("---\n"),
            (1, 4),
            PAGE,
            HEADER + "Evidence: `MAT-original` | p1 | v1 | 2026-12-28 | sprites",
            5,
            "MAT-original",
        ),
        (
            GLOSSARY,
            TERMS,
            TERMS.replace("Definition: Origin.", "~~~") + "~~~\n",
            (9, 11),
            QUICK,
            "`KN-sprites#scale`",
            1,
            "KN-sprites#scale",
        ),
        (
            GLOSSARY,
            TERMS,
            TERMS.replace("Definition: Origin.", "<!--") + "-->\n",
            (9, 11),
            QUICK,
            "`KN-sprites#scale`",
            1,
            "KN-sprites#scale",
        ),
        (GLOSSARY, TERMS, None, 2, PAGE, HEADER + "`KN-sprites`", 5, "KN-sprites"),
        (GLOSSARY, TERMS, None, 8, BACKGROUND, "\n`KN-sprites#pivot`", 2, "KN-sprites#pivot"),
        (GLOSSARY, TERMS, TERMS.replace("  - KN-art\n", ""), 6, BACKGROUND, "`KN-art#pivot`", 1, "KN-art#pivot"),
        (
            GLOSSARY,
            TERMS,
            TERMS.replace("KN-sprites", "KN-images"),
            2,
            PAGE,
            HEADER.replace("type:", "related: [KN-sprites]\ntype:"),
            3,
            "KN-sprites",
        ),
        (
            MATERIAL,
            RAW,
            RAW.replace("id: MAT-original\n", ""),
            2,
            PAGE,
            HEADER + "Evidence: `MAT-original` | page 1 | v1 | 2026-12-28 | sprites only",
            5,
            "MAT-original",
        ),
    ],
)
def test_staged_loss_points_to_declaration_and_untouched_source(
    tmp_path: Path,
    declaration: str,
    old: str,
    new: str | None,
    line: int | tuple[int, int],
    source: str,
    citation: str,
    source_line: int,
    address: str,
) -> None:
    root = tmp_path / "repo"
    env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    env["GIT_CEILING_DIRECTORIES"] = str(tmp_path.resolve())

    def git(*args: str) -> None:
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=env)

    write_files(root, {declaration: old, source: citation})
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "before")
    if new is None:
        (root / declaration).unlink()
    else:
        (root / declaration).write_text(new)
    git("add", declaration)
    (root / declaration).write_text(old)  # An unstaged restoration must not affect either side.
    ctx = _staged(root, tmp_path / "selected")
    result = evaluate_rules(ctx, [DOCUMENTS, RULE])
    assert not result.errors and not result.omissions
    [issue] = result.blocking_violations
    start, end = (line, line + 1) if isinstance(line, int) else line
    assert (issue.rule_id, issue.file, issue.line) == (RULE.id, declaration, start)
    assert issue.change_span == ctx.changes[declaration].span("before", start, end)
    assert address in issue.message and f"{source}:{source_line}" in issue.message
    assert not issue.fixable
    full = check(DOCUMENTS, ctx.workspace_root, settings=SETTINGS[DOCUMENTS.id].values)
    assert [(v.file, v.line) for v in full] == [(source, source_line)]
    assert (ctx.workspace_root / source).read_bytes() == (root / source).read_bytes() == citation.encode()
    git("add", declaration)
    restored = evaluate_rules(_staged(root, tmp_path / "restored"), [DOCUMENTS, RULE])
    assert restored.ok and not restored.violations


def test_topic_move_keeps_citations_intact(tmp_path: Path) -> None:
    moved = GLOSSARY.replace("sprites/", "images/")
    write_files(tmp_path, {moved: TERMS, PAGE: HEADER + "`KN-sprites#pivot`\n"})
    change = file_change(GLOSSARY, TERMS.encode(), b"", mode="working", base="prior", status="deleted")
    added = file_change(moved, b"", TERMS.encode(), mode="working", base="prior", status="added")
    ctx = RuleContext(tmp_path, changes={GLOSSARY: change, moved: added}, change_available=True)
    result = evaluate_rules(ctx, [RULE])
    assert result.ok and not result.violations


def test_promotion_directs_current_references_to_the_page_and_keeps_the_sibling(tmp_path: Path) -> None:
    after = TERMS.replace("## Pivot {#pivot}\nDefinition: Origin.\n", "")
    before = "`KN-sprites#pivot` and `KN-sprites#scale`\n"
    repaired = before.replace("KN-sprites#pivot", "KN-transform")
    write_files(tmp_path, {GLOSSARY: after, PAGE: HEADER + "Origin.\n", QUICK: repaired})
    changes = {
        GLOSSARY: file_change(
            GLOSSARY, TERMS.encode(), after.encode(), mode="working", base="prior", status="modified"
        ),
        QUICK: file_change(QUICK, before.encode(), repaired.encode(), mode="working", base="prior", status="modified"),
    }
    ctx = RuleContext(tmp_path, changes=changes, change_available=True, rule_settings=SETTINGS)
    result = evaluate_rules(ctx, [DOCUMENTS, RULE])
    assert result.ok and not result.violations
    assert "Origin." not in (tmp_path / GLOSSARY).read_text()
    assert (tmp_path / PAGE).read_text().count("Origin.") == 1


def test_only_current_visible_in_scope_sources_count(tmp_path: Path) -> None:
    after = TERMS.replace("{#pivot}", "{#center}")
    citation = "`KN-sprites#pivot`\n"
    write_files(
        tmp_path,
        {
            GLOSSARY: after,
            QUICK: "~~~\n" + citation + "~~~\n<!-- `KN-sprites#pivot` -->\n`KN-sprites#scale`\n",
            BACKGROUND: citation,
            MATERIAL: RAW + citation,
            "guides/outside.md": citation,
            "specs/2026-01/20260102-done/spec.md": "---\nid: SPEC-done\nstatus: completed\n---\n" + citation,
            PAGE: HEADER + "`KN-sprites#already-absent`\n",
        },
    )
    change = file_change(GLOSSARY, TERMS.encode(), after.encode(), mode="working", base="prior", status="modified")
    ctx = RuleContext(
        tmp_path,
        changed_files=[GLOSSARY],
        changes={GLOSSARY: change},
        change_available=True,
        exclude=(BACKGROUND,),
        rule_settings=SETTINGS,
    )
    result = evaluate_rules(ctx, [DOCUMENTS, RULE])
    assert result.ok and not result.violations


def test_unavailable_pairs_and_unrelated_material_citations_are_skipped(tmp_path: Path) -> None:
    write_files(tmp_path, {PAGE: HEADER + "Prose `MAT-original`\n", QUICK: "`KN-sprites`\n"})
    change = file_change(MATERIAL, RAW.encode(), b"", mode="working", base="prior", status="deleted")
    unavailable = replace(change, path=GLOSSARY, before=TERMS, available=False)
    ctx = RuleContext(
        tmp_path,
        changed_files=[MATERIAL, GLOSSARY],
        changes={MATERIAL: change, GLOSSARY: unavailable},
        change_available=True,
        rule_settings=SETTINGS,
    )
    result = evaluate_rules(ctx, [DOCUMENTS, RULE])
    assert result.ok and not result.violations
    assert [omission.code for omission in result.omissions] == ["RULE_CHANGE_EVIDENCE_UNAVAILABLE"]
