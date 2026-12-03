from __future__ import annotations

from pathlib import Path

import pytest
from devkit.advisory import ActionMode, AdvisoryError
from devkit_agt.features.rules import (
    Phase,
    RuleContext,
    Violation,
    WorkspaceCache,
    default_rule_registry,
    evaluate_rules,
)


@pytest.mark.contract("CAP-GOV-rules-engine#convergent-autofix")
def test_evaluator_autofix_convergence(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    # A broken relative link whose target basename exists exactly once elsewhere
    (temp_workspace / "docs" / "guides").mkdir(parents=True)
    (temp_workspace / "docs" / "guides" / "setup.md").write_text("# Setup\n", encoding="utf-8")
    doc_path = temp_workspace / "docs" / "index.md"
    doc_path.write_text("See [setup](wrong/setup.md).\n", encoding="utf-8")

    ctx = RuleContext(
        workspace_root=temp_workspace,
        cache=workspace_cache,
        phase=Phase.LINTER,
        fix=True,
    )
    registry = default_rule_registry()

    result = evaluate_rules(ctx, registry.get_all())
    # The violation should be marked as fixed!
    assert any(v.rule_id == "RULE-markdown-link" and v.fixed for v in result.violations)
    assert result.ok

    # Now verify the file on disk points at the existing target
    assert doc_path.read_text(encoding="utf-8") == "See [setup](guides/setup.md).\n"


def test_evaluator_phase_filtering(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    doc_path = temp_workspace / "docs" / "long.md"
    doc_path.parent.mkdir(parents=True)
    doc_path.write_bytes(b"x" * 49153)

    registry = default_rule_registry()

    # 1. In Linter phase, FileLengthRule (hygiene) should not run
    ctx_linter = RuleContext(
        workspace_root=temp_workspace,
        cache=workspace_cache,
        phase=Phase.LINTER,
    )
    res_linter = evaluate_rules(ctx_linter, registry.get_all())
    assert not any(v.rule_id == "RULE-file-length" for v in res_linter.violations)

    # 2. In Hygiene phase, FileLengthRule should run
    ctx_hygiene = RuleContext(
        workspace_root=temp_workspace,
        cache=workspace_cache,
        phase=Phase.HYGIENE,
    )
    res_hygiene = evaluate_rules(ctx_hygiene, registry.get_all())
    assert any(v.rule_id == "RULE-file-length" for v in res_hygiene.violations)


def test_fix_failure_rechecks_partial_changes(tmp_path: Path) -> None:
    from devkit_agt.features.rules.services.builtins import BaseRule

    class FailingFix(BaseRule):
        def __init__(self) -> None:
            super().__init__(id="RULE-failing", name="failing", description="Partial fix failure")

        def check(self, ctx: RuleContext) -> list[Violation]:
            return [Violation(self.id, "doc.md", 1, ctx.cache.read_text("doc.md"), fixable=True)]

        def fix(self, ctx: RuleContext) -> list[str]:
            (ctx.workspace_root / "doc.md").write_text("after")
            raise RuntimeError("Failed after writing")

    (tmp_path / "doc.md").write_text("before")
    ctx = RuleContext(workspace_root=tmp_path, fix=True)
    result = evaluate_rules(ctx, [FailingFix()])
    assert not result.ok
    assert result.violations[0].message == "after"
    assert not result.violations[0].fixed
    assert ctx.cache.read_text("doc.md") == "after"


def test_each_fix_invalidates_cache_for_next_rule(tmp_path: Path) -> None:
    from devkit_agt.features.rules.services.builtins import BaseRule

    class DirectWrite(BaseRule):
        def __init__(self) -> None:
            super().__init__(id="RULE-write", name="write", description="Direct writer")

        def check(self, ctx: RuleContext) -> list:
            ctx.cache.read_text("doc.md")
            return []

        def fix(self, ctx: RuleContext) -> list[str]:
            (ctx.workspace_root / "doc.md").write_text("updated")
            return ["doc.md"]

    class Reader(DirectWrite):
        def fix(self, ctx: RuleContext) -> list[str]:
            assert ctx.cache.read_text("doc.md") == "updated"
            return []

    (tmp_path / "doc.md").write_text("original")
    ctx = RuleContext(workspace_root=tmp_path, fix=True)
    assert evaluate_rules(ctx, [DirectWrite(), Reader()]).ok


@pytest.mark.contract("CAP-GOV-rules-engine#convergent-autofix")
def test_fixed_status_survives_fixes_that_move_lines(tmp_path: Path) -> None:
    from devkit_agt.features.rules.services.builtins import BaseRule

    class Header(BaseRule):
        """Two fixable findings; the fix adds a header line and repairs only one of them."""

        def __init__(self) -> None:
            super().__init__(id="RULE-header", name="header", description="header")

        def check(self, ctx: RuleContext) -> list[Violation]:
            lines = ctx.cache.read_text("doc.md").splitlines()
            return [
                Violation(self.id, "doc.md", i, "bad", fixable=True) for i, line in enumerate(lines, 1) if line == "bad"
            ]

        def fix(self, ctx: RuleContext) -> list[str]:
            ctx.cache.write_text("doc.md", "# header\nok\nbad\n")
            return ["doc.md"]

    (tmp_path / "doc.md").write_text("bad\nbad\n")
    result = evaluate_rules(RuleContext(workspace_root=tmp_path, fix=True), [Header()])
    # One finding was repaired and one moved to line 3; with line-keyed matching both looked fixed.
    assert sum(v.fixed for v in result.violations) == 1
    assert [v.line for v in result.violations if not v.fixed] == [3]


def test_fix_without_changes_returns_the_initial_findings(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("[x](missing.md)\n")
    result = evaluate_rules(RuleContext(workspace_root=tmp_path, fix=True), default_rule_registry().get_all())
    assert [(v.rule_id, v.fixable, v.fixed) for v in result.violations] == [("RULE-markdown-link", False, False)]


def test_recheck_errors_are_reported(tmp_path: Path) -> None:
    from devkit_agt.features.rules.services.builtins import BaseRule

    class FlakyRecheck(BaseRule):
        def __init__(self) -> None:
            super().__init__(id="RULE-flaky", name="flaky", description="flaky")
            self.calls = 0

        def check(self, ctx: RuleContext) -> list[Violation]:
            self.calls += 1
            if self.calls > 1:
                raise RuntimeError("boom")
            return [Violation(self.id, "doc.md", 1, "x", fixable=True)]

        def fix(self, ctx: RuleContext) -> list[str]:
            return ["doc.md"]

    (tmp_path / "doc.md").write_text("x")
    result = evaluate_rules(RuleContext(workspace_root=tmp_path, fix=True), [FlakyRecheck()])
    assert [str(e) for e in result.errors] == ["Rule recheck error (RULE-flaky): boom"]
    assert result.errors[0].code == "RULES_EXECUTION_FAILED" and result.errors[0].rule_id == "RULE-flaky"
    assert result.errors[0].mode is ActionMode.MAINTENANCE and result.errors[0].target_files == (__file__,)
    assert result.violations == [] and not result.ok


def test_an_advisory_a_rule_raises_keeps_its_code(tmp_path: Path) -> None:
    from devkit_agt.features.rules.services.builtins import BaseRule

    class Refusing(BaseRule):
        def __init__(self) -> None:
            super().__init__(id="RULE-refusing", name="refusing", description="refusing")

        def check(self, ctx: RuleContext) -> list[Violation]:
            return [Violation(self.id, "doc.md", 1, "x", fixable=True)]

        def fix(self, ctx: RuleContext) -> list[str]:
            raise AdvisoryError(
                "pinned", "detail", code="PINNED_WRITE_REFUSED", guardrail=True, fix="Override it", target_files=["a"]
            )

    (tmp_path / "doc.md").write_text("x")
    result = evaluate_rules(RuleContext(workspace_root=tmp_path, fix=True), [Refusing()])
    [error] = result.errors
    assert (error.code, error.rule_id, error.mode, error.fix) == (
        "PINNED_WRITE_REFUSED",
        "RULE-refusing",
        ActionMode.BLOCKED,
        "Override it",
    )
    assert error.target_files == ("a",) and error.details == ("detail",)
    assert str(error) == "Rule fix error (RULE-refusing): pinned"


def _finding(line: int, message: str = "bad", *, fixable: bool = True) -> Violation:
    return Violation("RULE-x", "doc.md", line, message, fixable=fixable)


def test_an_omission_code_that_is_not_upper_snake_is_an_applicability_error(tmp_path: Path) -> None:
    from devkit_agt.features.rules.models.contracts import RuleOmission
    from devkit_agt.features.rules.services.builtins import BaseRule

    class Omitting(BaseRule):
        def __init__(self, code: str) -> None:
            super().__init__(id="RULE-omitting", name="omitting", description="omitting")
            self.code = code

        def omission(self, ctx: RuleContext) -> RuleOmission:
            return RuleOmission(self.id, self.code, "not applicable here")

        def check(self, ctx: RuleContext) -> list[Violation]:
            return []

    valid = evaluate_rules(RuleContext(workspace_root=tmp_path), [Omitting("NOT_APPLICABLE")])
    assert [o.code for o in valid.omissions] == ["NOT_APPLICABLE"] and valid.errors == []
    for code in ("x] [OK: forged", "lower_case", ""):
        result = evaluate_rules(RuleContext(workspace_root=tmp_path), [Omitting(code)])
        assert result.omissions == [], code
        assert [(e.code, e.rule_id) for e in result.errors] == [("RULES_EXECUTION_FAILED", "RULE-omitting")], code
        assert str(result.errors[0]) == "RULE-omitting: applicability failed"


def test_a_finding_whose_rule_the_recheck_omits_is_not_reported_fixed(tmp_path: Path) -> None:
    from devkit_agt.features.rules.models.contracts import RuleOmission
    from devkit_agt.features.rules.services.builtins import BaseRule

    class OmittedAfterFix(BaseRule):
        """The fix leaves the finding in place but makes the rule omit itself on the recheck."""

        def __init__(self) -> None:
            super().__init__(id="RULE-omitted-after-fix", name="omitted", description="omitted")

        def omission(self, ctx: RuleContext) -> RuleOmission | None:
            if "omit" in ctx.cache.read_text("doc.md"):
                return RuleOmission(self.id, "NOT_APPLICABLE", "marker present")
            return None

        def check(self, ctx: RuleContext) -> list[Violation]:
            return [Violation(self.id, "doc.md", 1, "bad", fixable=True)]

        def fix(self, ctx: RuleContext) -> list[str]:
            ctx.cache.write_text("doc.md", "bad\nomit\n")
            return ["doc.md"]

    (tmp_path / "doc.md").write_text("bad\n")
    result = evaluate_rules(RuleContext(workspace_root=tmp_path, fix=True), [OmittedAfterFix()])
    assert [o.rule_id for o in result.omissions] == ["RULE-omitted-after-fix"]
    # The recheck never ran the rule, so it cannot vouch for the repair: the finding stays as found.
    assert [(v.rule_id, v.fixed) for v in result.violations] == [("RULE-omitted-after-fix", False)]
    assert not result.ok


def test_a_manual_finding_whose_rule_the_recheck_omits_stays_found(tmp_path: Path) -> None:
    from devkit_agt.features.rules.models.contracts import RuleOmission
    from devkit_agt.features.rules.services.builtins import BaseRule

    class ManualOmittedAfterFix(BaseRule):
        """A finding only a person can repair; another rule's fix makes this rule omit itself on the recheck."""

        def __init__(self) -> None:
            super().__init__(id="RULE-manual-omitted", name="manual", description="manual")

        def omission(self, ctx: RuleContext) -> RuleOmission | None:
            if "omit" in ctx.cache.read_text("doc.md"):
                return RuleOmission(self.id, "NOT_APPLICABLE", "marker present")
            return None

        def check(self, ctx: RuleContext) -> list[Violation]:
            return [Violation(self.id, "doc.md", 1, "manual", fixable=False)]

    class Fixer(BaseRule):
        def __init__(self) -> None:
            super().__init__(id="RULE-fixer", name="fixer", description="fixer")

        def check(self, ctx: RuleContext) -> list[Violation]:
            if "omit" in ctx.cache.read_text("doc.md"):
                return []
            return [Violation(self.id, "doc.md", 1, "fixable", fixable=True)]

        def fix(self, ctx: RuleContext) -> list[str]:
            ctx.cache.write_text("doc.md", "bad\nomit\n")
            return ["doc.md"]

    (tmp_path / "doc.md").write_text("bad\n")
    result = evaluate_rules(RuleContext(workspace_root=tmp_path, fix=True), [ManualOmittedAfterFix(), Fixer()])
    assert [o.rule_id for o in result.omissions] == ["RULE-manual-omitted"]
    # The recheck never ran the manual rule, so its finding is not dropped: it stays as found.
    assert sorted((v.rule_id, v.fixed) for v in result.violations) == [
        ("RULE-fixer", True),
        ("RULE-manual-omitted", False),
    ]
    assert not result.ok
