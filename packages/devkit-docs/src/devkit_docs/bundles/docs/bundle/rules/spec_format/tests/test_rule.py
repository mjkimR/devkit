"""``RULE-spec-format``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from devkit_agt.features.rules import RuleContext, Violation, evaluate_rules
from devkit_agt.features.rules.services.testing import check, load_rule, write_files

RULE = load_rule(__file__)
TODAY = "2026-03-14"  # the date the fix reads as today in every test here, never the real one
CONFIG = ".devkit/config.toml"
PATH_ISSUE = "Invalid partition path: "


def _found(violations: list[Violation]) -> list[tuple[str, int, str]]:
    """``(file, line, message)`` of the violations that remain (not fixed)."""
    return [(v.file, v.line, v.message) for v in violations if not v.fixed]


def _namespaces(*names: str) -> str:
    """``.devkit/config.toml`` registering a namespace per name, with source path ``packages/<name>``."""
    return "".join(f'[[tool.docs.namespaces]]\nname = "{name}"\npath = "packages/{name}"\n\n' for name in names)


class _FrozenDate(date):
    @classmethod
    def today(cls) -> _FrozenDate:
        return cls.fromisoformat(TODAY)


@pytest.fixture(autouse=True)
def _frozen_today(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pin the ``created_at`` the fix writes, so a run across midnight cannot see two dates."""
    monkeypatch.setattr("devkit_docs.features.governance.usecases.spec_format.date", _FrozenDate)


def test_required_frontmatter(tmp_path: Path) -> None:
    files = {
        "docs/behavior/capabilities/CAP-TEST-alpha.md": "---\nid: CAP-TEST-alpha\ntitle: T\nstatus: active\n---\n# T\n",
        "docs/behavior/capabilities/CAP-TEST-beta.md": "---\nid: CAP-TEST-beta\ntitle: Incomplete\n---\n# Incomplete\n",
        "docs/behavior/capabilities/CAP-TEST-gamma.md": "# Raw markdown without frontmatter\n",
        "docs/behavior/usecases/UC-blank.md": "---\nid: UC-blank\ntitle: ''\nstatus: 3\n---\n",
        "docs/work/proposals/x/proposal.md": "---\nid: PROP-x\ntitle: a\ntitle: b\nstatus: draft\n---\n",
    }
    violations = {(v.file, v.message, v.fixable) for v in check(RULE, tmp_path, files)}
    malformed = {v for v in violations if v[0] == "docs/work/proposals/x/proposal.md"}
    assert violations - malformed == {
        ("docs/behavior/capabilities/CAP-TEST-beta.md", "frontmatter is missing the required field 'status'", True),
        (
            "docs/behavior/capabilities/CAP-TEST-gamma.md",
            "document has no YAML frontmatter block (--- ... --- on the first line)",
            True,
        ),
        ("docs/behavior/usecases/UC-blank.md", "frontmatter is missing the required field 'title'", True),
        ("docs/behavior/usecases/UC-blank.md", "frontmatter field 'status' must be a string", False),
    }
    [(_, message, fixable)] = malformed
    assert message.startswith("frontmatter is malformed: invalid YAML frontmatter") and "duplicate key" in message
    assert not fixable


def test_unclosed_frontmatter(tmp_path: Path) -> None:
    assert _found(check(RULE, tmp_path, {"docs/behavior/usecases/UC-open.md": "---\nid: UC-open\n# Body\n"})) == [
        (
            "docs/behavior/usecases/UC-open.md",
            1,
            "frontmatter is malformed: frontmatter opened with '---' is never closed by a '---' or '...' line",
        )
    ]


def test_only_document_files_in_scope_are_checked(tmp_path: Path) -> None:
    paths = (
        "docs/behavior/capabilities/README.md",
        "docs/behavior/capabilities/CAP-template.md",
        "docs/behavior/capabilities/.drafts/CAP-x.md",
        "docs/behavior/capabilities/.CAP-x.md",
        "docs/work/proposals/x/materials/notes.md",
        "specs/2026-10/20261001-x/reconcile.md",
        "template/agents/skills/spec/SKILL.md",
    )
    assert check(RULE, tmp_path, dict.fromkeys(paths, "# no frontmatter\n")) == []


def test_only_targets_are_reported(tmp_path: Path) -> None:
    targets = [
        "docs/behavior/capabilities/CAP-test.md",
        "specs/test/reconcile.md",
        "template/agents/skills/spec/SKILL.md",
    ]
    files = dict.fromkeys([*targets, "docs/behavior/usecases/UC-other.md"], "# no frontmatter\n")
    assert [file for file, _, _ in _found(check(RULE, tmp_path, files, targets=targets))] == [targets[0]]


def test_fix_adds_frontmatter(tmp_path: Path) -> None:
    beta = tmp_path / "docs/behavior/capabilities/CAP-TEST-beta.md"
    gamma = tmp_path / "docs/behavior/capabilities/CAP-TEST-gamma.md"
    write_files(
        tmp_path,
        {
            "docs/behavior/capabilities/CAP-TEST-beta.md": "---\nid: CAP-TEST-beta\ntitle: Test Cap\n---\n# Test\n",
            "docs/behavior/capabilities/CAP-TEST-gamma.md": "# [CAP-TEST-gamma] Extracted Title\n\nSome body text\n",
        },
    )

    ctx = RuleContext(workspace_root=tmp_path, fix=True, dry_run=True)
    result = evaluate_rules(ctx, [RULE])
    assert result.errors == [] and len(_found(result.violations)) == 2
    assert "status" not in beta.read_text() and gamma.read_text().startswith("# ")

    fixed = check(RULE, tmp_path, fix=True)
    assert _found(fixed) == [] and len(fixed) == 2 and all(v.fixed for v in fixed)
    assert beta.read_text() == (
        f"---\nid: CAP-TEST-beta\ntitle: Test Cap\nstatus: planned\ncreated_at: {TODAY}\n---\n# Test\n"
    )
    assert gamma.read_text() == (
        f"---\nid: CAP-TEST-gamma\ntitle: Extracted Title\nstatus: planned\ncreated_at: {TODAY}\n---\n\n"
        "# [CAP-TEST-gamma] Extracted Title\n\nSome body text\n"
    )


def test_fix_fills_blank_fields_and_quotes_titles(tmp_path: Path) -> None:
    files = {
        "docs/behavior/usecases/UC-x.md": "---\r\nid: UC-x\r\ntitle:\r\nstatus: ~  # later\r\ncreated: 2026-01-01\r\n---\r\n",
        "docs/behavior/usecases/UC-y.md": "# Use case: the title\n",
    }
    assert _found(check(RULE, tmp_path, files, fix=True)) == []
    assert (
        tmp_path / "docs/behavior/usecases/UC-x.md"
    ).read_bytes().decode() == "---\r\nid: UC-x\r\ntitle: UC-x\r\nstatus: planned\r\ncreated: 2026-01-01\r\n---\r\n"
    assert (
        (tmp_path / "docs/behavior/usecases/UC-y.md")
        .read_text()
        .startswith("---\nid: UC-y\ntitle: 'Use case: the title'\n")
    )


def test_fix_leaves_accepted_and_malformed_files_alone(tmp_path: Path) -> None:
    texts = {
        "docs/behavior/capabilities/CAP-A-ok.md": "---\nid: CAP-A-ok\ntitle: T\nstatus: active\n---\n",
        "docs/behavior/capabilities/CAP-A-bad.md": "---\nid: [x\n---\n",
        "docs/behavior/capabilities/CAP-A-int.md": "---\nid: CAP-A-int\ntitle: T\nstatus: 1\n---\n",
    }
    assert {v.file for v in check(RULE, tmp_path, texts, fix=True)} == {
        "docs/behavior/capabilities/CAP-A-bad.md",
        "docs/behavior/capabilities/CAP-A-int.md",
    }
    assert all((tmp_path / path).read_text() == text for path, text in texts.items())


@pytest.mark.contract("CAP-GOV-spec-rules#namespaces")
def test_namespace_docs_roots_are_checked(tmp_path: Path) -> None:
    capability = "docs/packages/api/behavior/capabilities/auth/CAP-AUTH-x.md"
    files = {
        CONFIG: _namespaces("api"),
        capability: "# X\n",
        "docs/packages/api/behavior/usecases/auth/UC-x.md": "---\nid: UC-x\ntitle: X\n---\n",
        "docs/packages/api/system/architecture/ARCH-x.md": "# In scope\n",
        "docs/packages/api/behavior/capabilities/auth/materials/notes.md": "# out of scope\n",
        "docs/packages/web/behavior/capabilities/CAP-WEB-x.md": "# out of scope\n",
    }
    assert sorted((file, message) for file, _, message in _found(check(RULE, tmp_path, files))) == sorted(
        [
            (
                "docs/packages/api/system/architecture/ARCH-x.md",
                "document has no YAML frontmatter block (--- ... --- on the first line)",
            ),
            (capability, "document has no YAML frontmatter block (--- ... --- on the first line)"),
            ("docs/packages/api/behavior/usecases/auth/UC-x.md", "frontmatter is missing the required field 'status'"),
        ]
    )
    assert [
        file
        for file, _, _ in _found(check(RULE, tmp_path, targets=["docs/packages/api/behavior/usecases/auth/UC-x.md"]))
    ] == ["docs/packages/api/behavior/usecases/auth/UC-x.md"]
    assert _found(check(RULE, tmp_path, fix=True)) == []
    assert (tmp_path / capability).read_text().startswith("---\nid: CAP-AUTH-x\ntitle: X\nstatus: planned\n")


def _anchor(document_id: str, header: str = "") -> str:
    return f"---\nid: {document_id}\ntitle: T\nstatus: draft\n{header}---\n# T\n"


def test_lightweight_workspaces_need_no_formal_fields_or_artifacts(tmp_path: Path) -> None:
    queued = (
        "---\nid: PROP-later\ntitle: Later\nsummary: Keep imports cancellable.\ncreated_at: 2026-10-01\n"
        "status: queued\napproach: unassigned\n---\n## Request\nCancel imports.\n## Rationale\nLimit lost time.\n"
    )
    files = {
        CONFIG: _namespaces("api"),
        "docs/packages/api/work/proposals/PROP-later/proposal.md": queued,
        "specs/2026-10/20261001-now/spec.md": "---\nid: SPEC-now\ntitle: Now\nstatus: active\napproach: adaptive-dev\n---\n",
        "specs/2026-10/20261001-now/pickup.yaml": "proposal: PROP-now\n",
        "specs/2026-10/20261001-now/decisions.md": "# Decisions\n",
    }
    assert check(RULE, tmp_path, files, fix=True) == []


@pytest.mark.parametrize("record", ["envelopes/develop.yaml", "decisions/accept.yml", "plan.md", "target-docs.md"])
def test_reserved_files_prevent_workspace_history(tmp_path: Path, record: str) -> None:
    bundle = "specs/2026-10/20261001-now"
    anchor = f"{bundle}/spec.md"
    text = "---\nid: SPEC-now\ntitle: Now\nstatus: returned\napproach: adaptive-dev\n---\n"
    files = {anchor: text, f"{bundle}/{record}": ""}
    [finding] = check(RULE, tmp_path, files, fix=True)
    assert finding.file == anchor and record in finding.message and not finding.fixable
    assert (tmp_path / anchor).read_text() == text
    [companion] = check(RULE, tmp_path, targets=[f"{bundle}/{record}"])
    assert companion.file == f"{bundle}/{record}" and record in companion.message
    note = f"{bundle}/notes.md"
    assert check(RULE, tmp_path, {note: "# Notes\n"}, targets=[note]) == []


@pytest.mark.parametrize(
    "header",
    [
        "id: PROP-later\ntitle: Later\nstatus: queued\n",
        "id: PROP-later\nstatus: queued\napproach: unassigned\n",
        "title: Later\nstatus: queued\napproach: unassigned\n",
        "id: PROP-later\ntitle: Later\napproach: unassigned\n",
        "id: PROP-later\ntitle: Later\nstatus: queued\napproach: unassigned\nworkflow: null\n",
        "id: PROP-later\ntitle: Later\nstatus: queued\napproach: unassigned\npriority: urgent\n",
    ],
)
def test_fix_never_makes_a_queue_candidate_eligible(tmp_path: Path, header: str) -> None:
    path = "docs/work/proposals/PROP-later/proposal.md"
    text = (
        f"---\n{header}summary: Cancel imports.\ncreated_at: 2026-10-01\n---\n"
        "## Request\nCancel imports.\n## Rationale\nLimit lost time.\n"
    )
    [finding] = check(RULE, tmp_path, {path: text}, fix=True)
    assert not finding.fixable and "invalid workspace" in finding.message
    assert (tmp_path / path).read_text() == text


def test_invalid_namespace_and_malformed_spec_stay_visible(tmp_path: Path) -> None:
    path = "specs/2026-10/20261001-now/spec.md"
    text = "---\nid: SPEC-now\ntitle: Now\nstatus: completed\napproach: adaptive-dev\nnamespace: api\n---\n"
    assert any("not registered" in v.message for v in check(RULE, tmp_path, {path: text}))
    assert check(RULE, tmp_path, {CONFIG: _namespaces("api")}) == []
    for broken in (text.replace("completed", "[]"), text.replace("SPEC-now", "[]")):
        [finding] = check(RULE, tmp_path, {path: broken}, fix=True)
        assert not finding.fixable and "invalid workspace" in finding.message
        assert (tmp_path / path).read_text() == broken


def test_namespace_field_names_global_or_a_registered_namespace(tmp_path: Path) -> None:
    files = {
        CONFIG: _namespaces("api"),
        "docs/work/proposals/PROP-a/proposal.md": _anchor("PROP-a", "namespace: api\n"),
        "docs/work/proposals/PROP-b/proposal.md": _anchor("PROP-b", "namespace: global\n"),
        "docs/work/proposals/PROP-c/proposal.md": _anchor("PROP-c", "namespace: web\n"),
        "docs/work/proposals/PROP-d/proposal.md": _anchor("PROP-d"),
        "specs/2026-10/20261013-e/spec.md": _anchor("SPEC-e", "namespace: 3\n"),
        "specs/2026-10/20261013-e/plan.md": "---\nid: PLAN-e\nnamespace: web\n---\n",
        "specs/2026-10/20261013-f/spec.md": "---\nid: SPEC-f\ntitle: T\nstatus: completed\nnamespace: web\n---\n",
    }
    violations = check(RULE, tmp_path, files)
    assert _found(violations) == [
        (
            "docs/work/proposals/PROP-c/proposal.md",
            5,
            "frontmatter namespace 'web' is not global or a registered namespace",
        ),
        ("specs/2026-10/20261013-e/spec.md", 5, "frontmatter field 'namespace' must be a string"),
    ]
    assert violations[0].remediation.startswith("Set namespace to one of global, api (registered in")
    assert not any(v.fixable for v in violations)
    # A completed spec is work history: checked only when named.
    assert [v.file for v in check(RULE, tmp_path, targets=["specs/2026-10/20261013-f/spec.md"])] == [
        "specs/2026-10/20261013-f/spec.md"
    ]


def test_namespace_fields_are_rechecked_when_the_config_changes(tmp_path: Path) -> None:
    files = {
        CONFIG: _namespaces("api", "web"),
        "docs/work/proposals/PROP-a/proposal.md": _anchor("PROP-a", "namespace: web\n"),
        "specs/2026-10/20261013-b/spec.md": _anchor("SPEC-b", "namespace: web\n"),
        "specs/2026-10/20261013-c/spec.md": "---\nid: SPEC-c\ntitle: T\nstatus: completed\nnamespace: web\n---\n",
        "docs/behavior/usecases/UC-other.md": "---\nid: UC-other\ntitle: T\nstatus: active\n---\n# T\n",
    }
    assert check(RULE, tmp_path, files, targets=[CONFIG]) == []
    write_files(tmp_path, {CONFIG: _namespaces("api")})
    assert check(RULE, tmp_path, targets=["docs/behavior/usecases/UC-other.md"]) == []
    assert [v.file for v in check(RULE, tmp_path, targets=[CONFIG])] == [
        "docs/work/proposals/PROP-a/proposal.md",
        "specs/2026-10/20261013-b/spec.md",
    ]
    excluded = RuleContext(workspace_root=tmp_path, changed_files=[CONFIG], exclude=("docs/work/proposals/**",))
    assert [v.file for v in evaluate_rules(excluded, [RULE]).violations] == ["specs/2026-10/20261013-b/spec.md"]


def test_fix_derives_proposal_bundle_ids(tmp_path: Path) -> None:
    files = {
        "docs/work/proposals/PROP-fast/proposal.md": "# [PROP-fast] Fast\n",
        "docs/work/proposals/PROP-fast/target-docs.md": "---\ntitle: Target\nstatus: draft\n---\n",
        "docs/work/proposals/PROP-fast/decisions/PADR-cache.md": "---\ntitle: Cache\nstatus: draft\n---\n",
        "docs/work/proposals/PROP-single.md": "---\ntitle: Single\nstatus: draft\n---\n",
    }
    violations = check(RULE, tmp_path, files)
    assert all(v.fixable for v in violations) and len(violations) == 4
    assert _found(check(RULE, tmp_path, fix=True)) == []
    expected = {
        "docs/work/proposals/PROP-fast/proposal.md": "PROP-fast",
        "docs/work/proposals/PROP-fast/target-docs.md": "PROP-fast-target",
        "docs/work/proposals/PROP-fast/decisions/PADR-cache.md": "PADR-cache",
        "docs/work/proposals/PROP-single.md": "PROP-single",
    }
    for path, document_id in expected.items():
        assert f"\nid: {document_id}\n" in (tmp_path / path).read_text(), path


def test_fix_leaves_an_underivable_id_missing(tmp_path: Path) -> None:
    files = {
        "docs/work/proposals/PROP-fast/notes.md": "---\ntitle: Notes\nstatus: draft\n---\n",
        "docs/work/proposals/draft/proposal.md": "# Draft\n",
    }
    violations = check(RULE, tmp_path, files)
    missing = [v for v in violations if v.message == "frontmatter is missing the required field 'id'"]
    assert [v.file for v in missing] == ["docs/work/proposals/PROP-fast/notes.md"]
    assert not missing[0].fixable and "devkit rules fix" not in missing[0].remediation
    assert (tmp_path / "docs/work/proposals/PROP-fast/notes.md").read_text() == files[
        "docs/work/proposals/PROP-fast/notes.md"
    ]
    # The fix writes the other fields of a file without a block, leaving the id to be set by hand.
    assert _found(check(RULE, tmp_path, fix=True)) == [
        ("docs/work/proposals/PROP-fast/notes.md", 1, "frontmatter is missing the required field 'id'"),
        ("docs/work/proposals/draft/proposal.md", 1, "frontmatter is missing the required field 'id'"),
    ]
    assert (tmp_path / "docs/work/proposals/PROP-fast/notes.md").read_text() == files[
        "docs/work/proposals/PROP-fast/notes.md"
    ]
    assert (tmp_path / "docs/work/proposals/draft/proposal.md").read_text() == (
        f"---\ntitle: Draft\nstatus: draft\ncreated_at: {TODAY}\n---\n\n# Draft\n"
    )


def test_fix_derives_proposal_feedback_identity(tmp_path: Path) -> None:
    name = "docs/work/proposals/PROP-review/feedback/observed.md"
    write_files(tmp_path, {name: "---\ntitle: Observed\nstatus: open\n---\n# Observation\n"})
    check(RULE, tmp_path, fix=True)
    assert "id: FB-observed\n" in (tmp_path / name).read_text()
    assert not _found(check(RULE, tmp_path))


def test_new_proposal_feedback_defaults_to_open(tmp_path: Path) -> None:
    name = "docs/work/proposals/PROP-review/feedback/observed.md"
    write_files(tmp_path, {name: "# Observation\n"})
    check(RULE, tmp_path, fix=True)
    fixed = (tmp_path / name).read_text()
    assert "id: FB-observed" in fixed and "status: open" in fixed


def test_proposal_effort_hints_are_validated(tmp_path: Path) -> None:
    files = {
        "docs/work/proposals/PROP-ok/proposal.md": _anchor("PROP-ok", "planning_effort: low\ndev_effort: high\n"),
        "docs/work/proposals/PROP-omitted/proposal.md": _anchor("PROP-omitted"),
        "docs/work/proposals/PROP-bad/proposal.md": _anchor("PROP-bad", "planning_effort: extreme\ndev_effort: 3\n"),
        "docs/work/proposals/PROP-single.md": _anchor("PROP-single", "dev_effort: ''\n"),
        "docs/work/proposals/PROP-ok/target-docs.md": _anchor("PROP-ok-target", "planning_effort: extreme\n"),
        "specs/2026-10/20261013-e/spec.md": _anchor("SPEC-e", "dev_effort: extreme\n"),
    }
    violations = check(RULE, tmp_path, files, fix=True)
    assert _found(violations) == [
        (
            "docs/work/proposals/PROP-bad/proposal.md",
            5,
            "frontmatter planning_effort 'extreme' is not one of low | medium | high",
        ),
        (
            "docs/work/proposals/PROP-bad/proposal.md",
            6,
            "frontmatter field 'dev_effort' must be a string (low | medium | high)",
        ),
        ("docs/work/proposals/PROP-single.md", 5, "frontmatter dev_effort '' is not one of low | medium | high"),
    ]
    assert not any(v.fixable for v in violations)
    assert violations[0].remediation == "Set planning_effort to one of low | medium | high, or remove the field"


def test_milestone_fix_uses_planned_and_created_at(tmp_path: Path) -> None:
    path = "docs/work/roadmap/MS-release-1-0.md"
    check(RULE, tmp_path, {path: "# Release\n"}, fix=True)
    text = (tmp_path / path).read_text()
    assert "id: MS-release-1-0" in text and "status: planned" in text and "created_at:" in text
    assert check(RULE, tmp_path) == []


def test_milestone_status_is_validated_and_created_at_fixed_independently(tmp_path: Path) -> None:
    path = "docs/work/roadmap/MS-a.md"
    files = {path: "---\nid: MS-a\ntitle: A\nstatus: draft\ncreated: 2026-10-18\n---\n"}
    found = check(RULE, tmp_path, files, fix=True)
    assert any("milestone status" in v.message and not v.fixed for v in found)
    assert "created_at:" in (tmp_path / path).read_text()


def test_archive_format_fix_preserves_status_and_placement(tmp_path: Path) -> None:
    for status in ("done", "dropped"):
        path = f"docs/_archive/work/roadmap/MS-{status}.md"
        original = f"---\nid: MS-{status}\ntitle: History\nstatus: {status}\n---\n# Retained body\n"
        assert check(RULE, tmp_path, {path: original}) == []  # Existing default historical targeting.
        check(RULE, tmp_path, targets=[path], fix=True)
        result = (tmp_path / path).read_text()
        assert f"status: {status}" in result and "created_at:" in result
        assert result.endswith("# Retained body\n")
        assert not (tmp_path / f"docs/work/roadmap/MS-{status}.md").exists()


def test_namespace_milestones_are_checked_like_global_ones(tmp_path: Path) -> None:
    path = "docs/packages/api/work/roadmap/MS-a.md"
    files = {
        CONFIG: _namespaces("api"),
        path: "---\nid: MS-a\ntitle: A\nstatus: draft\n---\n",
        "docs/packages/web/work/roadmap/MS-b.md": "# Unregistered\n",
    }
    found = check(RULE, tmp_path, files)
    assert [v.file for v in found] == [path, path]
    assert any(
        v.message == "milestone status must be planned | active | done | dropped" and not v.fixable for v in found
    )
    assert any(v.message == "milestone is missing created_at" and v.fixable for v in found)
    found = check(RULE, tmp_path, fix=True)
    assert [(v.file, v.message) for v in found if not v.fixed] == [
        (path, "milestone status must be planned | active | done | dropped")
    ]
    assert "created_at:" in (tmp_path / path).read_text()
    assert (tmp_path / "docs/packages/web/work/roadmap/MS-b.md").read_text() == "# Unregistered\n"


def test_namespace_archive_format_fix_preserves_status_and_placement(tmp_path: Path) -> None:
    path = "docs/packages/api/_archive/work/roadmap/MS-done.md"
    original = "---\nid: MS-done\ntitle: History\nstatus: done\n---\n# Retained body\n"
    assert check(RULE, tmp_path, {CONFIG: _namespaces("api"), path: original}) == []
    check(RULE, tmp_path, targets=[path], fix=True)
    result = (tmp_path / path).read_text()
    assert "status: done" in result and "created_at:" in result and result.endswith("# Retained body\n")
    assert not (tmp_path / "docs/packages/api/work/roadmap/MS-done.md").exists()


def _milestone(document_id: str, status: str, header: str = "") -> str:
    return (
        f"---\nid: {document_id}\ntitle: {document_id}\nstatus: {status}\ncreated_at: 2026-11-04\n"
        f"summary: An English summary of {document_id}.\n{header}---\n# [{document_id}] {document_id}\n"
    )


def test_monorepo_namespace_milestones_pass_at_both_locations(tmp_path: Path) -> None:
    files = {
        CONFIG: _namespaces("api"),
        "docs/packages/api/work/roadmap/MS-api-launch.md": _milestone("MS-api-launch", "planned"),
        "docs/packages/api/_archive/work/roadmap/MS-api-done.md": _milestone("MS-api-done", "done"),
        "docs/work/roadmap/MS-foundation.md": _milestone("MS-foundation", "planned", "depends_on: [MS-api-launch]\n"),
    }
    assert check(RULE, tmp_path, files) == []
    assert check(RULE, tmp_path, targets=[path for path in files if path != CONFIG]) == []


def _role(identifier: str, extra: str = "") -> str:
    return f'---\nid: {identifier}\ntitle: S\nstatus: active\nsummary: "S."\n{extra}---\n# [{identifier}] S\n'


def test_area_is_allowed_exactly_on_area_scoped_roles(tmp_path: Path) -> None:
    files = {
        CONFIG: _namespaces("api"),
        "docs/system/designs/core/DESIGN-x/design.md": _role("DESIGN-x", "area: core\nentrypoints: []\n"),
        "docs/packages/api/system/domain/core/DOMAIN-y.md": _role("DOMAIN-y", "area: core\n"),
        "docs/system/designs/core/DESIGN-x/notes.md": "# Notes\nSupport for `DESIGN-x`.\n",
        "docs/system/designs/core/DESIGN-x/deep/notes.md": "# Deep notes\nSupport for `DESIGN-x`.\n",
    }
    assert _found(check(RULE, tmp_path, files)) == []
    operations = "docs/reference/operations/OPS-z.md"
    assert _found(check(RULE, tmp_path, {operations: _role("OPS-z", "area: core\n")})) == [
        (operations, 1, "frontmatter field 'area' is inapplicable to this role")
    ]


def test_a_bundle_anchor_derives_its_id_and_title_from_the_bundle_directory(tmp_path: Path) -> None:
    raw = "docs/system/designs/core/DESIGN-x/design.md"
    blank = "docs/packages/api/system/designs/core/DESIGN-y/design.md"
    files = {
        CONFIG: _namespaces("api"),
        raw: "Body without a heading.\n",
        blank: '---\nid: ""\ntitle: Y\nstatus: active\nsummary: "S."\narea: core\ncreated_at: 2026-01-01\n---\n# Y\n',
    }
    found = check(RULE, tmp_path, files, fix=True)
    assert {(v.file, v.message, v.fixed) for v in found if v.message.startswith(("frontmatter is", "document"))} == {
        (raw, "document has no YAML frontmatter block (--- ... --- on the first line)", True),
        (blank, "frontmatter is missing the required field 'id'", True),
    }
    assert (
        (tmp_path / raw)
        .read_text()
        .startswith(f"---\nid: DESIGN-x\ntitle: DESIGN-x\nstatus: planned\ncreated_at: {TODAY}\n---\n")
    )
    assert (tmp_path / blank).read_text().startswith("---\nid: DESIGN-y\ntitle: Y\n")


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
def test_role_support_stays_id_free_and_out_of_scope_whatever_its_state(tmp_path: Path, root: str) -> None:
    """Support is checked by `RULE-id-convention` alone: the fix never derives an ID for it from its file stem."""
    id_convention = load_rule(str(Path(__file__).parents[2] / "id_convention" / "tests" / "test_rule.py"))
    support = {
        f"{root}/system/designs/core/DESIGN-x/sub/plain.md": "# Plain\n",
        f"{root}/system/designs/core/notes/plain.md": "# Plain\nNames no bundle.\n",
        f"{root}/system/designs/core/DESIGN-x/detail.md": "---\nid: DESIGN-detail\n---\n# Detail\nDESIGN-x\n",
        f"{root}/system/domain/core/DOMAIN-y/artifacts/plain.md": "# Plain\n",
        f"{root}/reference/operations/misnamed/artifacts/plain.md": "# Plain\n",
    }
    files = {
        CONFIG: _namespaces("api"),
        f"{root}/system/designs/core/DESIGN-x/design.md": _role("DESIGN-x", "area: core\n"),
        f"{root}/system/domain/core/DOMAIN-y.md": _role("DOMAIN-y", "area: core\n"),
        **support,
    }
    assert check(RULE, tmp_path, files, fix=True) == []
    assert {path: (tmp_path / path).read_text() for path in support} == support
    assert sorted((v.file, v.message) for v in check(id_convention, tmp_path)) == sorted(
        [
            (
                f"{root}/system/designs/core/DESIGN-x/sub/plain.md",
                f"{PATH_ISSUE}role artifact must name its canonical parent in its text",
            ),
            (
                f"{root}/system/designs/core/notes/plain.md",
                f"{PATH_ISSUE}bundle directory must be named DESIGN-{{word-led-slug}}",
            ),
            (
                f"{root}/system/designs/core/DESIGN-x/detail.md",
                f"{PATH_ISSUE}identified Markdown inside a DESIGN bundle is a stray; only its design.md anchor carries an ID",
            ),
            (
                f"{root}/system/domain/core/DOMAIN-y/artifacts/plain.md",
                f"{PATH_ISSUE}role artifact must name its canonical parent in its text",
            ),
            (
                f"{root}/reference/operations/misnamed/artifacts/plain.md",
                f"{PATH_ISSUE}role artifact needs a same-kind canonical parent ID directory",
            ),
        ]
    )


LIVING_PATHS = {
    "CAP-A-x": "docs/behavior/capabilities/a/CAP-A-x.md",
    "UC-x": "docs/behavior/usecases/a/UC-x.md",
    "UX-x": "docs/behavior/ux/a/UX-x.md",
    "ARCH-01-x": "docs/system/architecture/ARCH-01-x.md",
    "DESIGN-x": "docs/system/designs/a/DESIGN-x/design.md",
    "DOMAIN-x": "docs/system/domain/a/DOMAIN-x.md",
    "OPS-x": "docs/reference/operations/OPS-x.md",
}


def _living(document_id: str, status: str | None) -> str:
    """A Living Spec document that passes every other check of the rule, with ``status`` (omitted when ``None``)."""
    area = "" if document_id.startswith(("ARCH-", "OPS-")) else "area: a\n"
    line = "" if status is None else f"status: {status}\n"
    return f'---\nid: {document_id}\ntitle: T\n{line}summary: "S."\n{area}created_at: 2026-01-01\n---\n# T\n'


def _status_reports(violations: list[Violation]) -> list[tuple[str, str, bool]]:
    return [(v.file, v.remediation, v.fixable) for v in violations if v.message.startswith("Living Spec status")]


@pytest.mark.contract("CAP-GOV-spec-rules#living-spec-status-values", "CAP-DOCS-document-model#living-spec-status")
def test_every_living_spec_kind_takes_planned_active_or_retired(tmp_path: Path) -> None:
    files = {
        path.replace(document_id, f"{document_id}{index}"): _living(f"{document_id}{index}", status)
        for document_id, path in LIVING_PATHS.items()
        for index, status in enumerate(("planned", "active", "retired"))
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.contract("CAP-GOV-spec-rules#living-spec-status-values")
@pytest.mark.parametrize("document_id", sorted(LIVING_PATHS))
def test_other_values_are_reported_with_a_remediation(tmp_path: Path, document_id: str) -> None:
    path = LIVING_PATHS[document_id]
    for status, fixable, hand in (
        ("draft", False, True),
        ("' Proposed'", False, True),
        ("completed", False, False),
        ("deprecated", True, False),
        ("Active", True, False),
    ):
        reports = _status_reports(check(RULE, tmp_path, {path: _living(document_id, status)}))
        assert len(reports) == 1, (document_id, status)
        _, remediation, is_fixable = reports[0]
        assert is_fixable is fixable and all(value in remediation for value in ("planned", "active", "retired"))
        assert ("not built yet" in remediation and "when it is built" in remediation) is hand


@pytest.mark.contract("CAP-GOV-spec-rules#legacy-status-fix")
def test_the_fix_rewrites_only_safe_legacy_values(tmp_path: Path) -> None:
    cases = {
        "deprecated  # old": "retired  # old",
        "Active": "active",
        '" RETIRED"': "retired",
        "draft": "draft",
        "proposed": "proposed",
        "completed": "completed",
    }
    files = {
        f"docs/behavior/capabilities/a/CAP-A-{n}.md": _living(f"CAP-A-{n}", status) for n, status in enumerate(cases)
    }
    found = check(RULE, tmp_path, files, fix=True)
    for n, (status, expected) in enumerate(cases.items()):
        path = f"docs/behavior/capabilities/a/CAP-A-{n}.md"
        assert (tmp_path / path).read_text() == _living(f"CAP-A-{n}", expected)
        remaining = [v for v in _status_reports([v for v in found if not v.fixed]) if v[0] == path]
        assert bool(remaining) is (status == expected)


@pytest.mark.contract("CAP-GOV-spec-rules#living-spec-missing-status")
def test_a_missing_living_spec_status_is_filled_with_planned(tmp_path: Path) -> None:
    files = {path: _living(document_id, None) for document_id, path in LIVING_PATHS.items()}
    files |= {
        "docs/work/roadmap/MS-a.md": "---\nid: MS-a\ntitle: A\ncreated_at: 2026-01-01\n---\n# A\n",
        "docs/work/proposals/PROP-p/proposal.md": "---\nid: PROP-p\ntitle: P\n---\n# P\n",
        "docs/work/proposals/PROP-p/feedback/seen.md": "---\nid: FB-seen\ntitle: S\n---\n# S\n",
    }
    check(RULE, tmp_path, files, fix=True)
    for document_id, path in LIVING_PATHS.items():
        expected = _living(document_id, None).replace("\n---\n#", "\nstatus: planned\n---\n#")
        assert (tmp_path / path).read_text() == expected, document_id
    assert "status: planned" in (tmp_path / "docs/work/roadmap/MS-a.md").read_text()
    assert "status: draft" in (tmp_path / "docs/work/proposals/PROP-p/proposal.md").read_text()
    assert "status: open" in (tmp_path / "docs/work/proposals/PROP-p/feedback/seen.md").read_text()


@pytest.mark.contract("CAP-GOV-spec-rules#architecture-in-scope")
def test_architecture_documents_are_checked_without_role_checks(tmp_path: Path) -> None:
    files = {
        CONFIG: _namespaces("api"),
        "docs/system/architecture/ARCH-01-bare.md": "# Bare\n",
        "docs/system/architecture/ARCH-02-untitled.md": "---\nid: ARCH-02-untitled\nstatus: active\n---\n# U\n",
        "docs/packages/api/system/architecture/ARCH-03-draft.md": "---\nid: ARCH-03-draft\ntitle: D\nstatus: draft\n---\n",
        "docs/system/architecture/ARCH-04-plain.md": "---\nid: ARCH-04-plain\ntitle: P\nstatus: active\nsummary: S.\n---\n",
        "docs/system/architecture/README.md": "# Architecture\n",
    }
    found = sorted((v.file, v.message) for v in check(RULE, tmp_path, files))
    assert found == sorted(
        [
            (
                "docs/system/architecture/ARCH-01-bare.md",
                "document has no YAML frontmatter block (--- ... --- on the first line)",
            ),
            ("docs/system/architecture/ARCH-02-untitled.md", "frontmatter is missing the required field 'title'"),
            (
                "docs/packages/api/system/architecture/ARCH-03-draft.md",
                "Living Spec status 'draft' is not planned | active | retired",
            ),
        ]
    )


@pytest.mark.contract("CAP-GOV-spec-rules#legacy-status-fix")
def test_a_legacy_value_the_fix_cannot_rewrite_is_not_fixable(tmp_path: Path) -> None:
    path = "docs/behavior/capabilities/a/CAP-A-x.md"
    text = _living("CAP-A-x", ">-\n  Active")
    found = _status_reports(check(RULE, tmp_path, {path: text}, fix=True))
    assert len(found) == 1 and found[0][2] is False and "rules fix" not in found[0][1]
    assert (tmp_path / path).read_text() == text


def _archived(path: str, root: str) -> str:
    """``path`` (under ``docs/``) moved into the archive of ``root``."""
    return path.replace("docs/", f"{root}/_archive/", 1)


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
@pytest.mark.contract("CAP-GOV-spec-rules#archive-in-scope", "CAP-DOCS-document-model#logical-path")
@pytest.mark.parametrize("document_id", sorted(LIVING_PATHS))
def test_an_archived_document_gets_the_checks_of_its_logical_directory(
    tmp_path: Path, root: str, document_id: str
) -> None:
    write_files(tmp_path, {CONFIG: _namespaces("api")})
    current = LIVING_PATHS[document_id].replace("docs/", f"{root}/", 1)
    archived = _archived(LIVING_PATHS[document_id], root)
    text = _living(document_id, "deprecated")
    in_place = [(v.message, v.fixable) for v in check(RULE, tmp_path, {current: text})]
    (tmp_path / current).unlink()
    found = check(RULE, tmp_path, {archived: text})
    assert in_place and [(v.file, v.message, v.fixable) for v in found] == [
        (archived, message, fixable) for message, fixable in in_place
    ]
    assert _found(check(RULE, tmp_path, fix=True)) == []
    assert (tmp_path / archived).read_text() == _living(document_id, "retired")
    assert not (tmp_path / current).exists()


@pytest.mark.parametrize("root", ["docs", "docs/packages/api"])
@pytest.mark.contract("CAP-GOV-spec-rules#archive-in-scope")
def test_the_archive_keeps_the_scope_exclusions_and_fixes(tmp_path: Path, root: str) -> None:
    archive = f"{root}/_archive"
    raw = f"{archive}/behavior/usecases/a/UC-raw.md"
    files = {
        CONFIG: _namespaces("api"),
        f"{archive}/system/designs/a/DESIGN-x/design.md": _living("DESIGN-x", "retired"),
        f"{archive}/system/designs/a/DESIGN-x/notes.md": "# Notes\nNo frontmatter, support of DESIGN-x.\n",
        f"{archive}/system/domain/a/DOMAIN-x/artifacts/table.md": "# Table\n",
        f"{archive}/behavior/capabilities/a/README.md": "# Area\n",
        f"{archive}/behavior/capabilities/materials/raw.md": "# Material\n",
        raw: "# Raw use case\n",
    }
    assert _found(check(RULE, tmp_path, files)) == [
        (raw, 1, "document has no YAML frontmatter block (--- ... --- on the first line)")
    ]
    assert _found(check(RULE, tmp_path, fix=True)) == []
    assert (
        (tmp_path / raw)
        .read_text()
        .startswith(f"---\nid: UC-raw\ntitle: Raw use case\nstatus: planned\ncreated_at: {TODAY}\n---\n")
    )


@pytest.mark.contract("CAP-GOV-spec-rules#archive-in-scope")
def test_a_package_archive_is_checked_only_for_a_registered_namespace(tmp_path: Path) -> None:
    files = {
        CONFIG: _namespaces("api"),
        "docs/packages/web/_archive/behavior/capabilities/a/CAP-A-x.md": "# Unregistered\n",
        "docs/_archive/direction/decisions/2026-12/20261207-x.md": "# Not a format-scoped directory\n",
    }
    assert check(RULE, tmp_path, files) == []
