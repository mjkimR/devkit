"""``RULE-document-reference``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from devkit_agt.features.rules import RulesRunError, Violation
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)


def _found(violations: list[Violation]) -> list[tuple[str, int, str]]:
    """``(file, line, message)`` of the violations that remain (not fixed)."""
    return [(v.file, v.line, v.message) for v in violations if not v.fixed]


def _doc(document_id: str, body: str = "", header: str = "", status: str = "active") -> str:
    return f"---\nid: {document_id}\nstatus: {status}\n{header}---\n{body}"


def test_resolvable_references_pass(tmp_path: Path) -> None:
    files = {
        "docs/a.md": _doc("CAP-A-a", "`UC-b`\n", "usecases:\n  - UC-b\n"),
        "docs/b.md": _doc("UC-b", "`CAP-A-a`\n", "capabilities: [CAP-A-a]\n"),
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.contract("CAP-DOCS-document-model#relation-fields")
def test_reference_problems(tmp_path: Path) -> None:
    files = {"docs/a.md": _doc("CAP-A-a", "`UC-none`\n", "usecases:\n  - CAP-A-a\n  - docs/b.md\nspec: [x]\n")}
    assert _found(check(RULE, tmp_path, files)) == [
        ("docs/a.md", 7, "spec must be one ID"),
        ("docs/a.md", 5, "usecases takes UC- IDs, got CAP-A-a"),
        ("docs/a.md", 6, "usecases must contain a full document ID, got 'docs/b.md'"),
        ("docs/a.md", 9, "no document has the ID UC-none"),
    ]


def test_returned_history_keeps_feedback_live_and_never_rewrites_notes(tmp_path: Path) -> None:
    bundle = "specs/2026-10/20261001-now"
    anchor, notes, feedback = f"{bundle}/spec.md", f"{bundle}/notes.md", f"{bundle}/feedback/issue.md"
    files = {
        anchor: _doc("SPEC-now", "`UC-gone`\n", "title: Now\napproach: adaptive-dev\n", status="returned"),
        notes: "`UC-old`\n",
        feedback: _doc("FB-issue", "`UC-old`\n"),
        "docs/a.md": _doc("UC-new", header="aliases: [UC-old]\n"),
    }
    settings = {"quick_references": ["specs/**/*.md"]}
    [finding] = check(RULE, tmp_path, files, settings=settings, fix=True)
    assert finding.file == feedback and finding.fixed
    assert (tmp_path / feedback).read_text().endswith("`UC-new`\n")
    findings = check(RULE, tmp_path, targets=[anchor, notes], settings=settings, fix=True)
    assert any(v.file == anchor and "UC-gone" in v.message for v in findings)
    assert (tmp_path / notes).read_text() == files[notes]
    assert (tmp_path / anchor).read_text() == files[anchor]


def test_adaptive_references_still_resolve_and_conflicts_disable_fixes(tmp_path: Path) -> None:
    path = "specs/2026-10/20261001-now/spec.md"
    header = "title: Now\napproach: adaptive-dev\ndepends_on: [SPEC-missing]\n"
    text = _doc("SPEC-now", "[UC-live]\n", header)
    files = {path: text, "docs/a.md": _doc("UC-live"), "docs/b.md": _doc("UC-b", "`PROP-now`\n")}
    findings = check(RULE, tmp_path, files, fix=True)
    assert any(v.file == path and "SPEC-missing" in v.message for v in findings)
    assert (tmp_path / "docs/b.md").read_text() == files["docs/b.md"]
    invalid = text.replace("active", "returned").replace("title:", "workflow: null\ntitle:")
    findings = check(RULE, tmp_path, {path: invalid}, fix=True)
    assert any(v.file == path and "UC-live" in v.message and not v.fixable for v in findings)
    assert (tmp_path / path).read_text() == invalid


def test_duplicates_and_shared_proposal_slugs(tmp_path: Path) -> None:
    files = {
        "docs/a.md": _doc("UC-dup"),
        "docs/b.md": _doc("UC-dup"),
        "docs/work/proposals/x/proposal.md": _doc("PROP-x"),
        "specs/2026-10/20261001-x/spec.md": _doc("SPEC-x"),
    }
    assert _found(check(RULE, tmp_path, files)) == [
        (
            "docs/work/proposals/x/proposal.md",
            1,
            "PROP-x shares its slug with SPEC-x (specs/2026-10/20261001-x/spec.md); a proposal and a spec cannot share"
            " a slug",
        ),
        ("docs/a.md", 1, "UC-dup is declared by 2 documents: docs/a.md, docs/b.md"),
        ("docs/b.md", 1, "UC-dup is declared by 2 documents: docs/a.md, docs/b.md"),
    ]


@pytest.mark.contract("CAP-DOCS-document-model#prose-references")
def test_brackets_and_handed_off_proposals_are_fixed(tmp_path: Path) -> None:
    files = {
        "specs/2026-10/20261001-x/spec.md": _doc("SPEC-x", "", "proposal: PROP-x\n"),
        "docs/a.md": _doc("CAP-A-a", "See [SPEC-x] and `PROP-x`, [link](https://x).\n"),
    }
    violations = check(RULE, tmp_path, files)
    assert {(v.message, v.fixable) for v in violations} == {
        ("prose reference SPEC-x must be written `SPEC-x`, not [SPEC-x]", True),
        ("PROP-x was handed off; reference `SPEC-x`", True),
    }
    fixed = check(RULE, tmp_path, fix=True)
    assert _found(fixed) == [] and all(v.fixed for v in fixed)
    assert (tmp_path / "docs/a.md").read_text().endswith("See `SPEC-x` and `SPEC-x`, [link](https://x).\n")
    assert "proposal: PROP-x" in (tmp_path / "specs/2026-10/20261001-x/spec.md").read_text()


@pytest.mark.contract("CAP-DOCS-document-model#full-ids-only")
def test_internal_path_links_must_be_ids(tmp_path: Path) -> None:
    files = {
        "docs/a/one.md": _doc(
            "CAP-A-one", "[two](../b/two.md) [readme](../b/README.md) [x](../b/two.md#h) ![i](../b/two.md)\n"
        ),
        "docs/b/two.md": _doc("UC-two"),
        "docs/b/README.md": "# readme\n",
    }
    assert _found(check(RULE, tmp_path, files)) == [
        ("docs/a/one.md", 5, "internal document link ../b/two.md must be the ID `UC-two`")
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#history", "CAP-GOV-spec-rules#materials")
def test_history_and_materials_are_skipped_unless_targeted(tmp_path: Path) -> None:
    files = {
        "specs/2026-10/20261001-done/spec.md": _doc("SPEC-done", "`UC-gone` [UC-x]\n", status="completed"),
        "docs/reference/materials/m.md": _doc("MAT-m", "`UC-gone`\n"),
    }
    assert check(RULE, tmp_path, files) == []
    targeted = _found(check(RULE, tmp_path, targets=["specs/2026-10/20261001-done/spec.md"]))
    assert [m for _, _, m in targeted] == ["no document has the ID UC-gone", "no document has the ID UC-x"]


@pytest.mark.contract("CAP-GOV-spec-rules#targeting")
def test_only_targets_are_reported(tmp_path: Path) -> None:
    files = {"docs/a.md": _doc("CAP-A-a", "`UC-none`\n"), "docs/b.md": _doc("CAP-A-b", "`UC-none`\n")}
    assert [file for file, _, _ in _found(check(RULE, tmp_path, files, targets=["docs/b.md"]))] == ["docs/b.md"]


def test_milestone_cycles_are_seen_through_untargeted_nodes(tmp_path: Path) -> None:
    files = {
        "docs/work/roadmap/MS-a.md": _doc("MS-a", header="depends_on: [MS-b]\nproposals: [PROP-x]\n"),
        "docs/work/roadmap/MS-b.md": _doc("MS-b", header="depends_on: [MS-a]\n"),
        "docs/work/proposals/PROP-x/proposal.md": _doc("PROP-x"),
    }
    found = check(RULE, tmp_path, files, targets=["docs/work/roadmap/MS-a.md"])
    assert len(found) == 1 and "dependency cycle includes MS-a" in found[0].message


@pytest.mark.contract("CAP-DOCS-document-model#provenance")
def test_milestone_wrong_kind_and_historical_origins(tmp_path: Path) -> None:
    files = {
        "docs/work/roadmap/MS-a.md": _doc("MS-a", header="depends_on: [PROP-x]\n"),
        "docs/work/proposals/PROP-x/proposal.md": _doc(
            "PROP-x", header="milestone: PROP-x\ndecomposed_from: PROP-deleted\n"
        ),
    }
    # The deleted decomposed_from origin is historical provenance: it yields no finding.
    assert _found(check(RULE, tmp_path, files)) == [
        (
            "docs/work/proposals/PROP-x/proposal.md",
            4,
            "milestone is obsolete. List proposal IDs in the milestone's proposals field",
        ),
        ("docs/work/roadmap/MS-a.md", 4, "depends_on takes MS- IDs, got PROP-x"),
    ]


@pytest.mark.contract("CAP-DOCS-document-model#provenance")
def test_self_cycle_and_wrong_provenance_shape(tmp_path: Path) -> None:
    files = {
        "docs/work/roadmap/MS-a.md": _doc("MS-a", header="depends_on: [MS-a]\n"),
        "docs/work/proposals/PROP-x/proposal.md": _doc("PROP-x", header="supersedes: MS-a\n"),
    }
    assert _found(check(RULE, tmp_path, files)) == [
        ("docs/work/proposals/PROP-x/proposal.md", 4, "milestone ID MS-a is valid only in milestone documents"),
        ("docs/work/proposals/PROP-x/proposal.md", 4, "supersedes takes PROP- IDs, got 'MS-a'"),
        ("docs/work/roadmap/MS-a.md", 1, "milestone dependency cycle includes MS-a"),
    ]


def test_decision_supersedes_names_an_accepted_adr_without_a_violation(tmp_path: Path) -> None:
    # SPEC-partial-adr-supersession: on a decision, supersedes is metadata; a partly replaced ADR stays accepted.
    files = {
        "docs/direction/decisions/2026-10/20261001-old.md": _doc(
            "ADR-old", "Superseded in part by `ADR-new`: its storage clause.\n", status="accepted"
        ),
        "docs/direction/decisions/2026-10/20261002-new.md": _doc(
            "ADR-new", header="supersedes: [ADR-old]\n", status="accepted"
        ),
        "docs/work/proposals/PROP-x/proposal.md": _doc("PROP-x", status="draft"),
        "docs/work/proposals/PROP-x/decisions/PADR-next.md": _doc(
            "PADR-next", header="proposal: PROP-x\nsupersedes: ADR-old\n", status="draft"
        ),
    }
    assert _found(check(RULE, tmp_path, files)) == []


_GLOSSARY_HEADER = "| Term | Definition | Owner | Avoid | Code identifiers |\n| :--- | :--- | :--- | :--- | :--- |\n"


def _owners(violations: list[Violation]) -> list[tuple[str, int, str]]:
    """The findings of the glossary Owner pass alone (the steering pass also reads other cited IDs)."""
    return _found([v for v in violations if "glossary Owner" in v.remediation])


def test_glossary_owner_resolution_without_indexing_or_autofix(tmp_path: Path) -> None:
    from devkit_docs.features.documents import DocumentIndex

    glossary = _GLOSSARY_HEADER + (
        "| one | definition | `CAP-A-valid`, [ADR-missing] | | |\n"
        "| two | definition | `UC-duplicate` | | |\n"
        "| three | definition | | | |\n"
    )
    files = {
        "docs/reference/background/glossary.md": glossary,
        "docs/a.md": _doc("CAP-A-valid"),
        "docs/b.md": _doc("UC-duplicate"),
        "docs/c.md": _doc("UC-duplicate"),
    }
    found = check(RULE, tmp_path, files, targets=["docs/reference/background/glossary.md"])
    assert _found(found) == [
        ("docs/reference/background/glossary.md", 3, "no document has the ID ADR-missing"),
        ("docs/reference/background/glossary.md", 4, "UC-duplicate is declared by 2 documents: docs/b.md, docs/c.md"),
    ]
    assert all(not v.fixable for v in found)
    assert all(d.path != "docs/reference/background/glossary.md" for d in DocumentIndex.load(tmp_path).documents)
    assert _found(check(RULE, tmp_path, targets=["docs/reference/background/glossary.md"], fix=True)) == _found(found)
    assert (tmp_path / "docs/reference/background/glossary.md").read_text() == glossary
    assert check(RULE, tmp_path, targets=["docs/a.md"]) == []
    assert (
        check(
            RULE,
            tmp_path,
            targets=["docs/reference/background/glossary.md"],
            exclude=["docs/reference/background/glossary.md"],
        )
        == []
    )


def test_glossary_only_visible_owner_cells_in_recognized_tables(tmp_path: Path) -> None:
    ignored_row = "| term | definition | `ADR-ignored` | | |\n"
    text = (
        "# Glossary\n\nProse `ADR-ignored`.\n\n"
        "```markdown\n" + _GLOSSARY_HEADER + ignored_row + "```\n\n"
        "<!--\n"
        + _GLOSSARY_HEADER
        + ignored_row
        + "-->\n\n"
        + _GLOSSARY_HEADER
        + "| `ADR-ignored` | `ADR-ignored` and a `pipe|code` and escaped \\| | `CAP-A-valid` | [ADR-ignored] | `ADR-ignored` |\n"
        + "| term | definition | <!-- `ADR-ignored` --> ~~`ADR-ignored`~~ \\`ADR-ignored\\` | | |\n"
        + "| term | definition | `[ADR-ignored]` [label](ADR-ignored) | | |\n"
        + "| term | definition | | | |\n\n"
        + "| Term | Definition | Notes |\n| --- | --- | --- |\n| x | y | `ADR-ignored` |\n\n"
        + "| Term | Definition | Owner | Avoid | Code identifiers |\n"
        + ignored_row
        + "\n"
        + _GLOSSARY_HEADER
        + "| last | definition | [CAP-A-valid] | | |\n"
    )
    found = check(
        RULE,
        tmp_path,
        {
            "docs/reference/background/glossary.md": text,
            "docs/a.md": _doc("CAP-A-valid"),
            "docs/other.md": _GLOSSARY_HEADER + ignored_row,
            "docs/packages/example/glossary.md": _GLOSSARY_HEADER + ignored_row,
        },
    )
    assert _owners(found) == []
    # Outside Owner cells, the steering pass reports each visible backticked ID once, in the steering glossary only.
    assert {(file, line) for file, line, _ in _found(found)} == {
        ("docs/reference/background/glossary.md", 3),
        ("docs/reference/background/glossary.md", 19),
        ("docs/reference/background/glossary.md", 26),
        ("docs/reference/background/glossary.md", 29),
    }


def test_glossary_table_state_ends_at_blank_or_fence(tmp_path: Path) -> None:
    row = "| term | definition | `ADR-missing` | | |\n"
    text = _GLOSSARY_HEADER + "\n" + row + "\n" + _GLOSSARY_HEADER + "```\nexample\n```\n" + row
    assert _owners(check(RULE, tmp_path, {"docs/reference/background/glossary.md": text})) == []
    assert _owners(
        check(RULE, tmp_path, {"docs/reference/background/glossary.md": text + "\n" + _GLOSSARY_HEADER + row})
    ) == [("docs/reference/background/glossary.md", 15, "no document has the ID ADR-missing")]


def test_glossary_uses_staged_snapshot_contents(tmp_path: Path) -> None:
    import subprocess

    from devkit_agt.features.rules.repositories.workspace.snapshot import git_snapshot, materialize_snapshot

    root = tmp_path / "repo"
    root.mkdir()

    # Inherited GIT_* (a hook's GIT_DIR or GIT_INDEX_FILE) would redirect git away from this repository; the ceiling
    # stops repository discovery from climbing out of tmp_path.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CEILING_DIRECTORIES"] = str(tmp_path.resolve())

    def git(*args: str) -> None:
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=env)

    git("init", "-q")
    git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "--allow-empty", "-qm", "init")
    (root / "docs/reference/background").mkdir(parents=True)
    glossary = root / "docs/reference/background/glossary.md"
    glossary.write_text(_GLOSSARY_HEADER + "| term | definition | `ADR-missing` | | |\n")
    git("add", "docs/reference/background/glossary.md")
    glossary.write_text(_GLOSSARY_HEADER + "| term | definition | | | |\n")
    snapshot = git_snapshot(root, staged=True)
    materialized = tmp_path / "snapshot"
    materialize_snapshot(snapshot, materialized)
    assert check(RULE, root) == []
    assert _found(check(RULE, materialized, targets=list(snapshot.changed))) == [
        ("docs/reference/background/glossary.md", 3, "no document has the ID ADR-missing")
    ]


def test_glossary_compact_empty_cells_keep_owner_and_following_rows(tmp_path: Path) -> None:
    text = (
        _GLOSSARY_HEADER
        + "|term|definition|`ADR-missing`|||\n"
        + "| term | definition | `ADR-next` | | |\n"
        + "term|definition|`ADR-no-border`||\n"
        + "| term | definition |\n"
        + "| term | definition | `ADR-extra` | | | ignored surplus |\n"
    )
    assert _found(check(RULE, tmp_path, {"docs/reference/background/glossary.md": text})) == [
        ("docs/reference/background/glossary.md", 3, "no document has the ID ADR-missing"),
        ("docs/reference/background/glossary.md", 4, "no document has the ID ADR-next"),
        ("docs/reference/background/glossary.md", 5, "no document has the ID ADR-no-border"),
        ("docs/reference/background/glossary.md", 7, "no document has the ID ADR-extra"),
    ]


def _aliased(document_id: str, aliases: str, body: str = "", header: str = "", status: str = "active") -> str:
    return _doc(document_id, body, f"aliases: [{aliases}]\n{header}", status)


@pytest.mark.contract("CAP-DOCS-document-model#renaming", "CAP-DOCS-document-model#rewriting")
def test_alias_references_are_fixed_in_current_documents(tmp_path: Path) -> None:
    files = {
        "docs/new.md": _aliased("UC-new", "UC-old", "Formerly `UC-old`.\n"),
        "docs/adr-new.md": _aliased("ADR-new", "ADR-old"),
        "docs/cap.md": _doc("CAP-A-a", "See [UC-old] and `ADR-old`.\n", "usecases:\n  - 'UC-old'\n"),
    }
    violations = check(RULE, tmp_path, files)
    assert {(v.file, v.message, v.fixable) for v in violations} == {
        ("docs/cap.md", "UC-old is an alias of UC-new; reference `UC-new`", True),
        ("docs/cap.md", "prose reference UC-old must be written `UC-old`, not [UC-old]", True),
        ("docs/cap.md", "ADR-old is an alias of ADR-new; reference `ADR-new`", True),
    }
    assert sum(v.message.startswith("UC-old is an alias") for v in violations) == 2
    fixed = check(RULE, tmp_path, fix=True)
    assert _found(fixed) == []
    text = (tmp_path / "docs/cap.md").read_text()
    assert "usecases:\n  - 'UC-new'\n" in text and text.endswith("See `UC-new` and `ADR-new`.\n")
    # A self-mention of a retired ID is deliberate: neither reported nor rewritten.
    assert (tmp_path / "docs/new.md").read_text() == files["docs/new.md"]
    assert check(RULE, tmp_path) == []


@pytest.mark.parametrize("value", ["UC-old", "'UC-old'", '"UC-old"'])
@pytest.mark.parametrize(
    "field",
    [
        "usecases: [&shared VALUE, *shared]",
        "usecases:\n  - &shared VALUE\n  - *shared",
        "usecases: [!!str &shared VALUE, *shared]",
        "usecases: [&shared VALUE]\nrelated_usecases: [*shared]",
    ],
)
def test_alias_fixes_preserve_yaml_anchors(tmp_path: Path, value: str, field: str) -> None:
    header = field.replace("VALUE", value) + "\n"
    files = {
        "docs/new.md": _aliased("UC-current-long", "UC-old"),
        "docs/cap.md": _doc("CAP-A-a", header=header),
    }
    check(RULE, tmp_path, files)
    fixed = check(RULE, tmp_path, fix=True)
    assert fixed and all(v.fixed for v in fixed)
    assert (tmp_path / "docs/cap.md").read_text() == files["docs/cap.md"].replace("UC-old", "UC-current-long")
    assert check(RULE, tmp_path) == []


@pytest.mark.parametrize("value", ["SPEC-old", "'SPEC-old'", '"SPEC-old"'])
def test_alias_fixes_preserve_anchors_shared_by_scalar_and_list_fields(tmp_path: Path, value: str) -> None:
    path = "docs/work/proposals/PROP-idea/proposal.md"
    files = {
        "specs/2026-10/20261001-new/spec.md": _aliased("SPEC-current-long", "SPEC-old"),
        path: _doc("PROP-idea", header=f"spec: &shared {value}\ndepends_on: [*shared]\n", status="draft"),
    }
    check(RULE, tmp_path, files)
    fixed = check(RULE, tmp_path, fix=True)
    assert fixed and all(v.fixed for v in fixed)
    assert (tmp_path / path).read_text() == files[path].replace("SPEC-old", "SPEC-current-long")
    assert check(RULE, tmp_path) == []


@pytest.mark.contract("CAP-DOCS-document-model#renaming")
def test_alias_references_in_history_stay(tmp_path: Path) -> None:
    files = {
        "docs/new.md": _aliased("UC-new", "UC-old"),
        "specs/2026-10/20261001-done/spec.md": _doc("SPEC-done", "`UC-old`\n", status="completed"),
        "docs/work/roadmap/MS-done.md": _doc("MS-done", "`UC-old`\n", status="done"),
    }
    assert check(RULE, tmp_path, files) == []
    check(RULE, tmp_path, fix=True)
    for name, text in files.items():
        assert (tmp_path / name).read_text() == text


def test_alias_references_in_decision_records_are_fixed(tmp_path: Path) -> None:
    files = {
        "docs/new.md": _aliased("UC-new", "UC-old"),
        "docs/direction/decisions/2026-10/20261001-x.md": _doc("ADR-x", "`UC-old`\n", status="accepted"),
        "docs/work/proposals/PROP-p/decisions/PADR-p.md": _doc("PADR-p", "`UC-old`\n", status="draft"),
        "docs/work/proposals/PROP-p/proposal.md": _doc("PROP-p", status="draft"),
    }
    assert {(v.file, v.fixable) for v in check(RULE, tmp_path, files)} == {
        ("docs/direction/decisions/2026-10/20261001-x.md", True),
        ("docs/work/proposals/PROP-p/decisions/PADR-p.md", True),
    }
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / "docs/direction/decisions/2026-10/20261001-x.md").read_text().endswith("`UC-new`\n")
    assert (tmp_path / "docs/work/proposals/PROP-p/decisions/PADR-p.md").read_text().endswith("`UC-new`\n")
    assert check(RULE, tmp_path) == []


def test_relation_field_typing_is_kept_for_aliases(tmp_path: Path) -> None:
    files = {
        "docs/new.md": _aliased("CAP-A-new", "CAP-A-old"),
        "docs/usecase.md": _doc("UC-s", header="usecases: [CAP-A-old]\n"),
    }
    assert _found(check(RULE, tmp_path, files)) == [("docs/usecase.md", 4, "usecases takes UC- IDs, got CAP-A-old")]


@pytest.mark.contract("CAP-DOCS-document-model#shape", "CAP-DOCS-document-model#canonical-mapping")
def test_alias_shape_and_collisions_are_identity_checks(tmp_path: Path) -> None:
    files = {
        "docs/reference/materials/m.md": _aliased("MAT-m", "MAT-old, CAP-A-x", "`UC-gone` `MAT-old`\n"),
        "docs/reference/materials/n.md": _aliased("MAT-n", "MAT-old"),
        "docs/a.md": _aliased("CAP-A-a", "CAP-A-b"),
        "docs/b.md": _doc("CAP-A-b"),
        "docs/ref.md": _doc("UC-r", "`MAT-old`\n"),
    }
    found = _found(check(RULE, tmp_path, files))
    assert ("docs/reference/materials/m.md", 4, "alias CAP-A-x must have the document's own prefix MAT-") in found
    collision = "alias MAT-old collides: it is declared by docs/reference/materials/m.md, docs/reference/materials/n.md"
    assert ("docs/reference/materials/m.md", 1, collision) in found and (
        "docs/reference/materials/n.md",
        1,
        collision,
    ) in found
    shadowed = "alias CAP-A-b collides: it is declared by docs/b.md, docs/a.md"
    assert ("docs/a.md", 1, shadowed) in found and ("docs/b.md", 1, shadowed) in found
    assert (
        "docs/ref.md",
        5,
        "MAT-old is an alias declared by 2 documents: docs/reference/materials/m.md, docs/reference/materials/n.md",
    ) in found
    # References written inside materials are not checked.
    assert not any(file.startswith("docs/reference/materials/") and "UC-gone" in message for file, _, message in found)
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / "docs/ref.md").read_text() == files["docs/ref.md"]


def test_reference_to_a_material_alias_is_fixed(tmp_path: Path) -> None:
    files = {"docs/reference/materials/m.md": _aliased("MAT-m", "MAT-old"), "docs/ref.md": _doc("UC-r", "`MAT-old`\n")}
    assert [v.message for v in check(RULE, tmp_path, files)] == ["MAT-old is an alias of MAT-m; reference `MAT-m`"]
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / "docs/ref.md").read_text().endswith("`MAT-m`\n")


def test_glossary_owner_naming_an_alias_is_fixed(tmp_path: Path) -> None:
    glossary = _GLOSSARY_HEADER + "| one | definition | `CAP-A-old` | | |\n"
    files = {"docs/reference/background/glossary.md": glossary, "docs/a.md": _aliased("CAP-A-new", "CAP-A-old")}
    found = check(RULE, tmp_path, files, targets=["docs/reference/background/glossary.md"])
    assert _found(found) == [
        ("docs/reference/background/glossary.md", 3, "Owner CAP-A-old is an alias of CAP-A-new; name `CAP-A-new`")
    ]
    assert found[0].fixable
    check(RULE, tmp_path, targets=["docs/reference/background/glossary.md"], fix=True)
    assert (tmp_path / "docs/reference/background/glossary.md").read_text() == glossary.replace(
        "CAP-A-old", "CAP-A-new"
    )


@pytest.mark.contract("CAP-DOCS-document-model#canonical-mapping")
def test_cycles_through_aliases(tmp_path: Path) -> None:
    files = {
        "docs/work/roadmap/MS-a.md": _doc("MS-a", header="depends_on: [MS-b-old]\n"),
        "docs/work/roadmap/MS-b.md": _aliased("MS-b", "MS-b-old", header="depends_on: [MS-a]\n"),
        "docs/work/proposals/PROP-x/proposal.md": _doc("PROP-x", header="depends_on: [PROP-y-old]\n", status="draft"),
        "docs/work/proposals/PROP-y/proposal.md": _aliased("PROP-y", "PROP-y-old", header="depends_on: [PROP-x]\n"),
    }
    messages = [v.message for v in check(RULE, tmp_path, files)]
    assert "milestone dependency cycle includes MS-a" in messages
    assert "unit dependency cycle includes PROP-x" in messages
    assert "PROP-y-old is an alias of PROP-y; reference `PROP-y`" in messages


def test_late_proposal_reference_is_fixed_to_the_canonical_spec(tmp_path: Path) -> None:
    files = {
        "specs/2026-10/20261001-new/spec.md": _aliased("SPEC-new", "SPEC-old"),
        "docs/a.md": _doc("CAP-A-a", "`PROP-old`\n"),
    }
    assert [v.message for v in check(RULE, tmp_path, files)] == ["PROP-old was handed off; reference `SPEC-new`"]
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / "docs/a.md").read_text().endswith("`SPEC-new`\n")
    assert check(RULE, tmp_path) == []


def test_handed_off_proposal_in_targeted_history_is_accepted(tmp_path: Path) -> None:
    # Handoff rewrites live references only; history cited the proposal while it existed and is never rewritten.
    done = "specs/2026-10/20261001-done/spec.md"
    files = {
        "specs/2026-10/20261002-x/spec.md": _doc("SPEC-x", "", "proposal: PROP-x\n"),
        done: _doc("SPEC-done", "Integrates before `PROP-x`.\n", "depends_on: [PROP-x]\n", status="completed"),
        "docs/work/roadmap/MS-done.md": _doc("MS-done", "`PROP-x`\n", status="done"),
    }
    targets = [done, "docs/work/roadmap/MS-done.md"]
    assert check(RULE, tmp_path, files, targets=targets) == []
    check(RULE, tmp_path, targets=targets, fix=True)
    for name, text in files.items():
        assert (tmp_path / name).read_text() == text


def test_handed_off_proposal_in_a_current_document_stays_fixable(tmp_path: Path) -> None:
    files = {
        "specs/2026-10/20261002-x/spec.md": _doc("SPEC-x"),
        "docs/a.md": _doc("CAP-A-a", "`PROP-x`\n"),
        "specs/2026-10/20261001-done/spec.md": _doc("SPEC-done", "`PROP-x`\n", status="completed"),
    }
    violations = check(RULE, tmp_path, files)
    assert [(v.file, v.message, v.fixable) for v in violations] == [
        ("docs/a.md", "PROP-x was handed off; reference `SPEC-x`", True)
    ]


def test_unknown_proposal_in_targeted_history_stays_an_error(tmp_path: Path) -> None:
    done = "specs/2026-10/20261001-done/spec.md"
    files = {done: _doc("SPEC-done", "`PROP-gone`\n", "depends_on: [PROP-gone]\n", status="completed")}
    violations = check(RULE, tmp_path, files, targets=[done])
    assert sorted((v.message, v.fixable) for v in violations) == [
        ("depends_on target PROP-gone resolves to 0 documents; expected one anchor", False),
        ("no document has the ID PROP-gone", False),
    ]


def test_proposal_beside_a_spec_alias_shares_its_slug(tmp_path: Path) -> None:
    files = {
        "specs/2026-10/20261001-new/spec.md": _aliased("SPEC-new", "SPEC-old"),
        "docs/work/proposals/PROP-old/proposal.md": _doc("PROP-old", status="draft"),
    }
    assert _found(check(RULE, tmp_path, files)) == [
        (
            "docs/work/proposals/PROP-old/proposal.md",
            1,
            "PROP-old shares its slug with SPEC-old (specs/2026-10/20261001-new/spec.md); a proposal and a spec cannot"
            " share a slug",
        )
    ]


def test_the_old_glossary_path_is_no_longer_read(tmp_path: Path) -> None:
    files = {"docs/glossary.md": _GLOSSARY_HEADER + "| term | definition | `ADR-missing` | | |\n"}
    assert check(RULE, tmp_path, files) == []


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_ids_cited_in_steering_files_resolve_with_alias_fixes_without_edges(tmp_path: Path) -> None:
    from devkit_docs.features.documents import DocumentIndex

    product = (
        "---\ntitle: Product\nsummary: Read before naming a feature.\n---\n"
        "See `CAP-A-missing`, `CAP-A-old` and `CAP-A-new`.\n\n```\n`CAP-A-fenced`\n```\n"
    )
    glossary = _GLOSSARY_HEADER + "| one | definition | `CAP-A-gone` | | |\n\nProse `CAP-A-gone`.\n"
    files = {
        "docs/reference/background/product.md": product,
        "docs/reference/background/glossary.md": glossary,
        "docs/reference/background/README.md": "`CAP-A-readme`\n",
        "docs/reference/background/sub/a.md": "`CAP-A-nested`\n",
        "docs/a.md": _aliased("CAP-A-new", "CAP-A-old"),
    }
    found = check(RULE, tmp_path, files)
    assert sorted(_found(found)) == [
        ("docs/reference/background/glossary.md", 3, "no document has the ID CAP-A-gone"),
        ("docs/reference/background/glossary.md", 5, "no document has the ID CAP-A-gone"),
        ("docs/reference/background/product.md", 5, "CAP-A-old is an alias of CAP-A-new; name `CAP-A-new`"),
        ("docs/reference/background/product.md", 5, "no document has the ID CAP-A-missing"),
    ]
    assert sum(v.fixable for v in found) == 1
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / "docs/reference/background/product.md").read_text() == product.replace("CAP-A-old", "CAP-A-new")
    index = DocumentIndex.load(tmp_path)
    assert all(not d.path.startswith("docs/reference/background/") for d in index.documents)
    assert check(RULE, tmp_path, targets=["docs/a.md"]) == []


def test_ids_cited_in_a_namespace_steering_file_resolve_with_alias_fixes(tmp_path: Path) -> None:
    from devkit_docs.features.documents import DocumentIndex

    steering = "docs/packages/api/reference/background/product.md"
    product = "---\ntitle: Product\nsummary: Read before naming a feature.\n---\nSee `CAP-A-old` and `CAP-A-missing`.\n"
    files = {
        ".devkit/config.toml": '[[tool.docs.namespaces]]\nname = "api"\npath = "packages/api"\n',
        steering: product,
        "docs/packages/api/reference/background/README.md": "`CAP-A-readme`\n",
        "docs/packages/other/reference/background/product.md": "`CAP-A-unregistered`\n",
        "docs/a.md": _aliased("CAP-A-one", "CAP-A-old"),
    }
    found = check(RULE, tmp_path, files, targets=[steering])
    assert [(v.file, v.line, v.column, v.message, v.fixable) for v in found] == [
        (steering, 5, 5, "CAP-A-old is an alias of CAP-A-one; name `CAP-A-one`", True),
        (steering, 5, 21, "no document has the ID CAP-A-missing", False),
    ]
    assert all(d.path != steering for d in DocumentIndex.load(tmp_path).documents)
    fixed = check(RULE, tmp_path, targets=[steering], fix=True)
    assert (tmp_path / steering).read_text() == product.replace("CAP-A-old", "CAP-A-one")
    assert [v.fixed for v in fixed] == [True, False]
    assert _found(check(RULE, tmp_path, targets=[steering], fix=True)) == [
        (steering, 5, "no document has the ID CAP-A-missing")
    ]
    assert (tmp_path / steering).read_text() == product.replace("CAP-A-old", "CAP-A-one")
    assert check(RULE, tmp_path, targets=["docs/packages/other/reference/background/product.md"]) == []


_QUICK = ("docs/reference/development/x.md", "guides/install/y.md", "packages/p/README.md", "tools/t/README.md")


@pytest.mark.contract("CAP-DOCS-document-model#renaming")
def test_an_alias_cited_in_a_quick_reference_is_fixed(tmp_path: Path) -> None:
    files: dict[str, str] = {"docs/a.md": _aliased("ADR-new", "ADR-old")}
    files.update({path: "# Notes\n\nSee `ADR-old` and `ADR-new`; ADR-old in prose stays.\n" for path in _QUICK})
    violations = check(RULE, tmp_path, files)
    assert sorted((v.file, v.line, v.column, v.message, v.fixable) for v in violations) == [
        (path, 3, 5, "ADR-old is an alias of ADR-new; reference `ADR-new`", True) for path in sorted(_QUICK)
    ]
    fixed = check(RULE, tmp_path, fix=True)
    assert all(v.fixed for v in fixed)
    for path in _QUICK:
        assert (tmp_path / path).read_text() == "# Notes\n\nSee `ADR-new` and `ADR-new`; ADR-old in prose stays.\n"
    assert check(RULE, tmp_path) == []


def test_an_unresolved_id_cited_in_a_quick_reference_is_an_error(tmp_path: Path) -> None:
    quick = "guides/y.md"
    text = "`UC-none` `UC-dup` `UC-shared`\n"
    files = {
        "docs/a.md": _aliased("UC-a", "UC-shared"),
        "docs/b.md": _aliased("UC-b", "UC-shared"),
        "docs/c.md": _doc("UC-dup"),
        "docs/d.md": _doc("UC-dup"),
        quick: text,
    }
    found = [v for v in check(RULE, tmp_path, files) if v.file == quick]
    assert [(v.line, v.column, v.message, v.fixable) for v in found] == [
        (1, 1, "no document has the ID UC-none", False),
        (1, 11, "UC-dup is declared by 2 documents: docs/c.md, docs/d.md", False),
        (1, 20, "UC-shared is an alias declared by 2 documents: docs/a.md, docs/b.md", False),
    ]
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / quick).read_text() == text


def test_only_visible_citations_of_unindexed_quick_references_are_checked(tmp_path: Path) -> None:
    masked = (
        "UC-plain in prose, `see UC-span` with more text, ~~`UC-struck`~~, \\`UC-escaped\\`.\n\n"
        "<!-- `UC-comment` -->\n\n```\n`UC-fenced`\n```\n\n    `UC-indented`\n"
    )
    files = {
        "docs/reference/development/masked.md": masked,
        "README.md": "`UC-root`\n",
        "packages/p/docs/README.md": "`UC-nested`\n",
        "examples/README.md": "`UC-example`\n",
        "docs/reference/development/indexed.md": _doc("CAP-A-indexed", "`UC-indexed`\n"),
    }
    # The ID-bearing file is checked once, as an indexed document.
    assert _found(check(RULE, tmp_path, files)) == [
        ("docs/reference/development/indexed.md", 5, "no document has the ID UC-indexed")
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#fixes")
def test_quick_references_follow_targets_and_exclusions(tmp_path: Path) -> None:
    files = {
        "docs/a.md": _aliased("UC-new", "UC-old"),
        "guides/a.md": "`UC-old`\n",
        "guides/b.md": "`UC-old`\n",
    }
    assert [v.file for v in check(RULE, tmp_path, files, targets=["guides/b.md"])] == ["guides/b.md"]
    assert [v.file for v in check(RULE, tmp_path, exclude=["guides/a.md"])] == ["guides/b.md"]
    check(RULE, tmp_path, targets=["guides/b.md"], fix=True)
    assert (tmp_path / "guides/a.md").read_text() == "`UC-old`\n"
    assert (tmp_path / "guides/b.md").read_text() == "`UC-new`\n"
    (tmp_path / "guides/b.md").write_text("`UC-old`\n")
    check(RULE, tmp_path, exclude=["guides/a.md"], fix=True)
    assert (tmp_path / "guides/a.md").read_text() == "`UC-old`\n"
    assert (tmp_path / "guides/b.md").read_text() == "`UC-new`\n"


@pytest.mark.contract("CAP-GOV-spec-rules#tuning")
def test_the_quick_reference_set_is_a_setting(tmp_path: Path) -> None:
    files = {"notes/n.md": "`UC-none`\n", "guides/y.md": "`UC-none`\n"}
    custom = check(RULE, tmp_path, files, settings={"quick_references": ["notes/**/*.md"]})
    assert [v.file for v in custom] == ["notes/n.md"]
    assert check(RULE, tmp_path, settings={"quick_references": []}) == []
    with pytest.raises(RulesRunError) as raised:
        check(RULE, tmp_path, settings={"quick_references": ["../x"]})
    assert [problem.code for problem in raised.value.problems] == ["RULES_SETTINGS_INVALID"]


def test_the_guide_documents_the_quick_references_and_the_decision_record_fix() -> None:
    guide = (Path(__file__).parents[1] / "guide.md").read_text()
    assert "never rewrites an alias reference in an ADR or PADR" not in guide
    assert "`quick_references`" in guide
    for default in (
        "docs/reference/development/**/*.md",
        "docs/reference/development/**/*.md",
        "guides/**/*.md",
        "packages/*/README.md",
        "tools/*/README.md",
    ):
        assert f"`{default}`" in guide, default


def test_missing_feedback_in_history_is_allowed_but_active_reference_is_reported(tmp_path: Path) -> None:
    done = "specs/2026-10/20261001-done/spec.md"
    active = "docs/a.md"
    files = {
        done: _doc("SPEC-done", "`FB-missing`\n", status="completed"),
        active: _doc("CAP-A-a", "`FB-missing`\n"),
    }
    violations = check(RULE, tmp_path, files, targets=[done, active])
    assert len(violations) == 1
    assert violations[0].file == active
    assert "FB-missing" in violations[0].message


def test_ambiguous_feedback_in_targeted_history_remains_an_error(tmp_path: Path) -> None:
    done = "specs/2026-10/20261001-done/spec.md"
    files = {
        done: _doc("SPEC-done", "`FB-retired`\n", status="completed"),
        "specs/2026-10/feedback/20261001-a.md": _aliased("FB-a", "FB-retired", status="resolved"),
        "specs/2026-10/feedback/20261001-b.md": _aliased("FB-b", "FB-retired", status="resolved"),
    }
    assert _found(check(RULE, tmp_path, files, targets=[done])) == [
        (
            done,
            5,
            "FB-retired is an alias declared by 2 documents: specs/2026-10/feedback/20261001-a.md,"
            " specs/2026-10/feedback/20261001-b.md",
        )
    ]


@pytest.mark.parametrize("leading", ["|", "", "  |"])
def test_owner_alias_fixes_preserve_table_spans_and_delimiters(tmp_path: Path, leading: str) -> None:
    glossary = (
        _GLOSSARY_HEADER
        + leading
        + " term | [CAP-A-old] in definition |  [CAP-A-old] and `CAP-A-old`  | [CAP-A-old] | value | extra |\n"
        + leading
        + " short | definition | [CAP-A-old]\n"
    )
    files = {"docs/reference/background/glossary.md": glossary, "docs/a.md": _aliased("CAP-A-longer", "CAP-A-old")}
    check(RULE, tmp_path, files, fix=True)
    expected = glossary.replace("  [CAP-A-old] and `CAP-A-old`  ", "  [CAP-A-longer] and `CAP-A-longer`  ").replace(
        "definition | [CAP-A-old]\n", "definition | [CAP-A-longer]\n"
    )
    assert (tmp_path / "docs/reference/background/glossary.md").read_text() == expected
    assert _found(check(RULE, tmp_path)) == []
    assert check(RULE, tmp_path, fix=True) == []


def test_steering_fixes_keep_masking_targeting_and_uncertain_references(tmp_path: Path) -> None:
    body = "`CAP-A-old` [CAP-A-old] `CAP-A-missing` `CAP-A-shared`\n<!-- `CAP-A-old` -->\n```\n`CAP-A-old`\n```\n"
    files = {
        "docs/reference/background/a.md": body,
        "docs/reference/background/b.md": body,
        "docs/a.md": _aliased("CAP-A-new", "CAP-A-old, CAP-A-shared"),
        "docs/b.md": _aliased("CAP-A-other", "CAP-A-shared"),
    }
    check(
        RULE,
        tmp_path,
        files,
        targets=["docs/reference/background/a.md"],
        exclude=["docs/reference/background/a.md"],
        fix=True,
    )
    assert (tmp_path / "docs/reference/background/a.md").read_text() == body
    check(RULE, tmp_path, targets=["docs/reference/background/a.md"], fix=True)
    assert (tmp_path / "docs/reference/background/a.md").read_text() == body.replace("`CAP-A-old`", "`CAP-A-new`", 1)
    assert (tmp_path / "docs/reference/background/b.md").read_text() == body
    remaining = check(RULE, tmp_path, targets=["docs/reference/background/a.md"])
    assert sorted((v.file, v.message, v.fixable) for v in remaining) == [
        (
            "docs/reference/background/a.md",
            "CAP-A-shared is an alias declared by 2 documents: docs/a.md, docs/b.md",
            False,
        ),
        ("docs/reference/background/a.md", "no document has the ID CAP-A-missing", False),
    ]


def test_bracket_owner_alias_fixes_respect_masking_and_uncertainty(tmp_path: Path) -> None:
    glossary = (
        _GLOSSARY_HEADER
        + "| term | definition | [CAP-A-old] [CAP-A-missing] [CAP-A-shared] | | |\n"
        + "\n<!--\n"
        + _GLOSSARY_HEADER
        + "| hidden | definition | [CAP-A-old] | | |\n-->\n"
        + "\n```\n"
        + _GLOSSARY_HEADER
        + "| code | definition | [CAP-A-old] | | |\n```\n"
    )
    files = {
        "docs/reference/background/glossary.md": glossary,
        "docs/a.md": _aliased("CAP-A-new", "CAP-A-old, CAP-A-shared"),
        "docs/b.md": _aliased("CAP-A-other", "CAP-A-shared"),
    }
    check(RULE, tmp_path, files, fix=True)
    assert (tmp_path / "docs/reference/background/glossary.md").read_text() == glossary.replace(
        "[CAP-A-old]", "[CAP-A-new]", 1
    )


@pytest.mark.parametrize("first", ["`term`", "~~term~~", "`code with spaces`"])
def test_masked_first_cell_without_outer_pipe_does_not_shift_owner(tmp_path: Path, first: str) -> None:
    glossary = _GLOSSARY_HEADER + first + " | definition | [CAP-A-old] | [CAP-A-old] | code\n"
    files = {"docs/reference/background/glossary.md": glossary, "docs/a.md": _aliased("CAP-A-new", "CAP-A-old")}
    found = check(RULE, tmp_path, files)
    assert len(found) == 1 and found[0].fixable
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / "docs/reference/background/glossary.md").read_text() == glossary.replace(
        "[CAP-A-old]", "[CAP-A-new]", 1
    )
    assert check(RULE, tmp_path, fix=True) == []


@pytest.mark.contract("CAP-GOV-spec-rules#namespaces")
def test_cross_namespace_milestone_dependency_resolves(tmp_path: Path) -> None:
    files = {
        ".devkit/config.toml": '[[tool.docs.namespaces]]\nname = "api"\npath = "packages/api"\n',
        "docs/work/roadmap/MS-g.md": _doc("MS-g", header="depends_on: [MS-x]\n"),
        "docs/packages/api/work/roadmap/MS-x.md": _doc("MS-x"),
    }
    assert check(RULE, tmp_path, files) == []


def test_namespace_glossary_owners_are_checked_and_fixed(tmp_path: Path) -> None:
    path = "docs/packages/api/reference/background/glossary.md"
    row = _GLOSSARY_HEADER + "| one | definition | [CAP-A-old] | | |\n"
    files = {
        ".devkit/config.toml": '[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n',
        path: row,
        "docs/reference/background/glossary.md": _GLOSSARY_HEADER + "| one | definition | `CAP-A-missing` | | |\n",
        "docs/packages/api/reference/background/product.md": "\n\n`CAP-A-missing`\n",
        "docs/a.md": _doc("CAP-A-new", header="aliases: [CAP-A-old]\n"),
    }
    found = check(RULE, tmp_path, files)
    assert [(v.file, v.line, v.message, v.fixable) for v in found] == [
        ("docs/reference/background/glossary.md", 3, "no document has the ID CAP-A-missing", False),
        (path, 3, "Owner CAP-A-old is an alias of CAP-A-new; name `CAP-A-new`", True),
        ("docs/packages/api/reference/background/product.md", 3, "no document has the ID CAP-A-missing", False),
    ]
    fixed = check(RULE, tmp_path, targets=[path], fix=True)
    assert not _found(fixed)
    assert "[CAP-A-new]" in (tmp_path / path).read_text()


_RULED = "1. **Some Rule**: text\n2. **Other**: text\n"


def _rule_files(citations: str) -> dict[str, str]:
    return {
        "docs/behavior/capabilities/a/CAP-A-x.md": _doc("CAP-A-x", _RULED, "aliases: [CAP-A-old]\n"),
        "docs/behavior/usecases/a/UC-a.md": _doc("UC-a", citations),
    }


def test_rule_citations_of_declared_slugs_pass(tmp_path: Path) -> None:
    assert check(RULE, tmp_path, _rule_files("`CAP-A-x#some-rule` and `CAP-A-x#other`\n")) == []


@pytest.mark.contract("CAP-DOCS-document-model#explicit-rule-id", "CAP-DOCS-document-model#rule-citations")
def test_a_citation_of_an_explicit_rule_id_passes_and_its_name_is_no_rule(tmp_path: Path) -> None:
    files = _rule_files("`CAP-A-x#equipment-upgrade` `CAP-A-x#pinned` `CAP-A-x#named`\n")
    files["docs/behavior/capabilities/a/CAP-A-x.md"] = _doc(
        "CAP-A-x", "1. **장비 강화** {#equipment-upgrade}: text\n2. **Named** {#pinned}: text\n"
    )
    assert [(v.line, v.message) for v in check(RULE, tmp_path, files)] == [(5, "CAP-A-x declares no rule named")]


@pytest.mark.contract("CAP-DOCS-document-model#rule-citations", "CAP-DOCS-document-model#prose-references")
def test_invalid_and_undeclared_fragments_are_reported_in_documents(tmp_path: Path) -> None:
    files = _rule_files("`CAP-A-x#missing` `CAP-A-x#Bad Name` `CAP-A-x#` `CAP-A-gone#a` `CAP-A-old#some-rule`\n")
    assert [
        (v.line, v.message, v.fixable)
        for v in check(RULE, tmp_path, files)
        if v.file == "docs/behavior/usecases/a/UC-a.md"
    ] == [
        (5, "CAP-A-x declares no rule missing", False),
        (5, "rule citation CAP-A-x#Bad Name has no valid slug ([a-z0-9] words joined by '-')", False),
        (5, "rule citation CAP-A-x# has no valid slug ([a-z0-9] words joined by '-')", False),
        (5, "no document has the ID CAP-A-gone", False),
        (5, "CAP-A-old is an alias of CAP-A-x; reference `CAP-A-x`", True),
    ]


@pytest.mark.contract("CAP-DOCS-document-model#rule-citations")
def test_stale_rule_citations_in_history_are_not_reported(tmp_path: Path) -> None:
    files = _rule_files("")
    files["specs/2026-10/20261001-done/spec.md"] = _doc("SPEC-done", "`CAP-A-x#missing`\n", status="completed")
    files["docs/reference/materials/m.md"] = _doc("MAT-m", "`CAP-A-x#missing`\n")
    assert check(RULE, tmp_path, files) == []
    assert check(RULE, tmp_path, targets=["specs/2026-10/20261001-done/spec.md"]) == []


def test_rule_citations_in_steering_files_and_quick_references_are_checked(tmp_path: Path) -> None:
    files = _rule_files("")
    text = "See `CAP-A-x#some-rule`, `CAP-A-x#missing` and `CAP-A-x#Bad Name`.\n"
    files["docs/reference/background/product.md"] = (
        "---\ntitle: Product\nsummary: Read before naming a feature.\n---\n" + text
    )
    files["guides/a.md"] = text
    found = sorted((v.file, v.line, v.column, v.message) for v in check(RULE, tmp_path, files))
    assert found == [
        ("docs/reference/background/product.md", 5, 26, "CAP-A-x declares no rule missing"),
        (
            "docs/reference/background/product.md",
            5,
            48,
            "rule citation CAP-A-x#Bad Name has no valid slug ([a-z0-9] words joined by '-')",
        ),
        ("guides/a.md", 1, 26, "CAP-A-x declares no rule missing"),
        ("guides/a.md", 1, 48, "rule citation CAP-A-x#Bad Name has no valid slug ([a-z0-9] words joined by '-')"),
    ]


@pytest.mark.contract("CAP-DOCS-document-model#rule-citations")
def test_an_alias_rule_citation_in_a_quick_reference_keeps_its_fragment(tmp_path: Path) -> None:
    files = _rule_files("")
    files["guides/a.md"] = "`CAP-A-old#some-rule`\n"
    assert [(v.message, v.fixable) for v in check(RULE, tmp_path, files)] == [
        ("CAP-A-old is an alias of CAP-A-x; reference `CAP-A-x`", True)
    ]
    check(RULE, tmp_path, fix=True)
    assert (tmp_path / "guides/a.md").read_text() == "`CAP-A-x#some-rule`\n"


@pytest.mark.contract("CAP-DOCS-document-model#prose-references", "CAP-DOCS-document-model#rewriting")
def test_a_bracket_rule_citation_is_converted_whole(tmp_path: Path) -> None:
    files = _rule_files("[CAP-A-x#some-rule] and [CAP-A-old#other] stay `CAP-A-x#some-rule`.\n")
    violations = check(RULE, tmp_path, files)
    assert {(v.message, v.fixable) for v in violations} == {
        ("prose reference CAP-A-x#some-rule must be written `CAP-A-x#some-rule`, not [CAP-A-x#some-rule]", True),
        ("prose reference CAP-A-old#other must be written `CAP-A-old#other`, not [CAP-A-old#other]", True),
        ("CAP-A-old is an alias of CAP-A-x; reference `CAP-A-x`", True),
    }
    check(RULE, tmp_path, fix=True)
    expected = _doc("UC-a", "`CAP-A-x#some-rule` and `CAP-A-x#other` stay `CAP-A-x#some-rule`.\n")
    assert (tmp_path / "docs/behavior/usecases/a/UC-a.md").read_text() == expected
    assert check(RULE, tmp_path, fix=True) == []
    assert (tmp_path / "docs/behavior/usecases/a/UC-a.md").read_text() == expected


@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes", "CAP-GOV-spec-rules#planned-rule-notices")
def test_marker_text_is_never_reported_and_never_rewritten(tmp_path: Path) -> None:
    """A marker yields no reference, so neither the check nor its fix touches the IDs a legacy marker names, missing,
    aliased or handed off."""
    files = {
        "docs/work/proposals/PROP-live/proposal.md": _doc("PROP-live", "", "aliases: [PROP-old]\n", status="accepted"),
        "specs/2026-10/20261001-done/spec.md": _doc("SPEC-done", "", "proposal: PROP-done\n", status="planned"),
        "docs/behavior/capabilities/a/CAP-A-a.md": _doc(
            "CAP-A-a",
            "1. **Gone**: [planned: PROP-gone] text\n"
            "2. **Aliased**: [planned: PROP-old] text\n"
            "3. **Handed**: [planned: PROP-done] text\n"
            "4. **Other**: [planned: ADR-none] text\n"
            "5. **Bare**: [planned] text\n",
        ),
    }
    assert _found(check(RULE, tmp_path, files)) == []
    before = (tmp_path / "docs/behavior/capabilities/a/CAP-A-a.md").read_text()
    assert check(RULE, tmp_path, fix=True) == []
    assert (tmp_path / "docs/behavior/capabilities/a/CAP-A-a.md").read_text() == before
