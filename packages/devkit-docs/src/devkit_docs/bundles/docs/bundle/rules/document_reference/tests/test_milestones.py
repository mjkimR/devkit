"""Milestone membership and isolation in the deployed document reference rule."""

from pathlib import Path

import pytest
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)
MILESTONE = "docs/work/roadmap/MS-one.md"
MEMBER = "docs/work/proposals/PROP-one/proposal.md"
SPEC = "specs/2026-10/20261001-one/spec.md"


def test_raw_tokens_in_any_markdown_are_errors_at_the_source(tmp_path: Path) -> None:
    files = {
        MILESTONE: "---\nid: MS-one\n---\n",
        MEMBER: "---\nid: PROP-one\nother: 'MS-one'\n---\nMS-one, `MS-one`, [MS-one]\n",
        SPEC.replace("-one", "-old"): "---\nid: SPEC-old\nstatus: completed\n---\nMS-stale\n",
        "docs/work/roadmap/README.md": "[one](MS-one.md)\n",
        "docs/decisions/materials/x.md": "```\nMS-any\n```\n",
        "guides/example.md": "Look up MS-missing\n",
        "docs/reference/background/context.md": "`MS-missing`\n",
        "docs/packages/code/README.md": "namespace:MS-one\n",
        "specs/notes.md": "<!-- MS-one -->\n_MS-one_\n",
    }
    found = check(RULE, tmp_path, files, fix=True)
    assert sorted((v.line, v.column) for v in found if v.file == MEMBER) == [(3, 9), (5, 1), (5, 10), (5, 20)]
    assert {v.file for v in found} == files.keys() - {MILESTONE}
    assert all("only in milestone documents" in v.message and not v.fixable for v in found)
    assert len(found) == 12
    assert (tmp_path / MEMBER).read_text() == files[MEMBER]


def test_grammar_internal_references_and_adaptive_notes_are_allowed(tmp_path: Path) -> None:
    files = {
        MILESTONE: "---\nid: MS-one\ndepends_on: [MS-two]\nproposals: [PROP-one]\n---\n`MS-two`\n",
        "docs/packages/code/work/roadmap/MS-two.md": "---\nid: MS-two\nproposals: []\n---\nMS-one\n",
        MEMBER: "---\nid: PROP-one\n---\nMS-<slug> SMS-other EXAMPLES-MS-foo\n",
        ".devkit/adaptive-dev.md": "Start with `MS-unknown` and MS-one.\n",
    }
    assert check(RULE, tmp_path, files, settings={"quick_references": [".devkit/adaptive-dev.md"]}) == []


@pytest.mark.parametrize("name", ["reconcile.md", "target-docs.md"])
def test_only_structured_target_files_are_path_evidence(tmp_path: Path, name: str) -> None:
    path = SPEC.replace("spec.md", name)
    evidence = "docs/work/roadmap/MS-one.md"
    text = f"---\ntargets:\n  - file: {evidence}\n    reason: MS-one\n---\n  - file: {evidence}\n"
    assert [v.line for v in check(RULE, tmp_path, {path: text})] == [4, 6]


@pytest.mark.parametrize(
    "value", ["PROP-one", "[PROP-one, PROP-one]", "[SPEC-one]", "[PROP-absent]", "[PROP-old]", "[PROP-one-target]"]
)
def test_only_unique_exact_proposal_anchors_are_members(tmp_path: Path, value: str) -> None:
    files = {
        MILESTONE: f"---\nid: MS-one\nproposals: {value}\n---\n",
        MEMBER: "---\nid: PROP-one\naliases: [PROP-old]\n---\n",
        MEMBER.replace("proposal.md", "target-docs.md"): "---\nid: PROP-one-target\n---\n",
    }
    [finding] = check(RULE, tmp_path, files, fix=True)
    assert finding.file == MILESTONE and "proposals" in finding.message and not finding.fixable


def test_handoff_fix_never_converts_membership_to_a_spec(tmp_path: Path) -> None:
    files = {
        MILESTONE: "---\nid: MS-one\nproposals: [PROP-one]\n---\n`PROP-one`\n",
        SPEC: "---\nid: SPEC-one\nproposal: PROP-one\n---\n",
    }
    findings = check(RULE, tmp_path, files, fix=True)
    assert any("proposals" in v.message and not v.fixable for v in findings)
    assert (tmp_path / MILESTONE).read_text() == files[MILESTONE].replace("`PROP-one`", "`SPEC-one`")


def test_ownership_uses_all_milestones_but_reports_only_targets(tmp_path: Path) -> None:
    other = "docs/packages/code/_archive/work/roadmap/MS-closed.md"
    files = {
        MILESTONE: "---\nid: MS-one\nproposals: [PROP-one]\n---\n",
        other: "---\nid: MS-closed\nstatus: done\nproposals: [PROP-one]\n---\n",
        MEMBER: "---\nid: PROP-one\n---\n",
    }
    for target in (MILESTONE, other):
        [finding] = check(RULE, tmp_path, files, targets=[target])
        assert finding.file == target and "multiple milestones" in finding.message
    assert len(check(RULE, tmp_path, files)) == 2


@pytest.mark.parametrize("field", ["milestone: null", "proposals: []"])
def test_membership_fields_forbidden_on_other_kinds_even_in_history(tmp_path: Path, field: str) -> None:
    [finding] = check(RULE, tmp_path, {SPEC: f"---\nid: SPEC-one\nstatus: completed\n{field}\n---\n"})
    assert finding.file == SPEC and field.split(":")[0] in finding.message
