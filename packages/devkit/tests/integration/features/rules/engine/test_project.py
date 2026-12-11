from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
from devkit_agt.features.rules import (
    COMMIT_INDEX_VARIABLE,
    Phase,
    ProjectRun,
    RulesConfigError,
    RulesDirError,
    RulesRunError,
    TargetError,
    WorkspaceCache,
    build_project_registry,
    expand_targets,
    git_snapshot,
    load_project_rules,
    run_project_rules,
)
from testsupport.rules import digests, init_repo, write_receipt

BROKEN = "[broken](missing.md)\n"

EXTRA_RULE = """from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class ExtraRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-extra", name="extra", description="from rules_dir")

    def check(self, ctx: RuleContext) -> list[Violation]:
        return []
"""


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _files(run_violations: list) -> list[str]:
    return sorted(v.file for v in run_violations)


def _git(root: Path, *args: str) -> None:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=env)


def test_whole_workspace_run_applies_exclude(tmp_path: Path) -> None:
    _write(tmp_path, "docs/a.md", BROKEN)
    _write(tmp_path, "vendor/b.md", BROKEN)
    run = run_project_rules(tmp_path)
    assert _files(run.result.violations) == ["docs/a.md", "vendor/b.md"]
    assert not run.ok and run.errors == [] and run.context is not None

    _write(tmp_path, ".devkit/config.toml", '[rules]\nexclude = ["vendor/**"]\n')
    run = run_project_rules(tmp_path)
    assert _files(run.result.violations) == ["docs/a.md"]
    assert run.config.exclude == ("vendor/**",)
    assert run.context is not None and run.context.exclude == ("vendor/**",)
    assert run.workspace_root == tmp_path.resolve() and run.phase is Phase.LINTER


def test_explicit_targets_apply_exclude_and_expand_directories(tmp_path: Path) -> None:
    _write(tmp_path, "docs/a.md", BROKEN)
    _write(tmp_path, "docs/sub/c.md", BROKEN)
    _write(tmp_path, "vendor/b.md", BROKEN)
    _write(tmp_path, ".devkit/config.toml", '[rules]\nexclude = ["vendor/**"]\n')
    run = run_project_rules(tmp_path, targets=["vendor/b.md"])
    assert run.result.violations == [] and run.ok
    run = run_project_rules(tmp_path, targets=["docs", tmp_path / "docs/a.md"])
    assert _files(run.result.violations) == ["docs/a.md", "docs/sub/c.md"]


def test_an_empty_selection_checks_nothing(tmp_path: Path) -> None:
    _write(tmp_path, "docs/a.md", BROKEN)
    (tmp_path / "empty").mkdir()
    for targets in ([], ["empty"]):
        run = run_project_rules(tmp_path, targets=targets)
        assert run.context is None and run.result.violations == [] and run.ok


def test_invalid_targets(tmp_path: Path) -> None:
    with pytest.raises(TargetError, match="outside the workspace"):
        run_project_rules(tmp_path, targets=["../elsewhere.md"])
    with pytest.raises(TargetError, match="not an existing file or directory"):
        run_project_rules(tmp_path, targets=["missing.md"])


def test_expand_targets_deduplicates(tmp_path: Path) -> None:
    _write(tmp_path, "docs/a.md", "x")
    root = tmp_path.resolve()
    assert expand_targets(root, WorkspaceCache(root), ["docs/a.md", "docs", "docs/a.md"]) == ["docs/a.md"]


def test_an_explicit_file_in_an_ignored_directory_is_checked_as_is(tmp_path: Path) -> None:
    for root in (tmp_path / "plain", init_repo(tmp_path / "repo")):
        _write(root, "node_modules/pkg/a.md", BROKEN)
        _write(root, ".venv/notes.md", BROKEN)
        _write(root, "docs/ok.md", "x\n")
        # Directory expansion still skips dependency directories; a file named directly is checked by every rule.
        assert run_project_rules(root, targets=["."]).result.violations == []
        run = run_project_rules(root, targets=["node_modules/pkg/a.md", ".venv/notes.md"])
        assert sorted(v.file for v in run.result.violations) == [".venv/notes.md", "node_modules/pkg/a.md"]


def test_explicit_targets_under_the_pinned_directories_are_refused(tmp_path: Path) -> None:
    _write(tmp_path, ".devkit/managed/team/guide.md", "x\n")
    _write(tmp_path, ".devkit/overrides/team/guide.md", "x\n")
    (tmp_path / "link").symlink_to(tmp_path / ".devkit/managed/team")
    for target in (".devkit/managed/team/guide.md", ".devkit/overrides/team", ".devkit/overrides", "link/guide.md"):
        with pytest.raises(TargetError, match="receipt-pinned copy") as refused:
            run_project_rules(tmp_path, targets=[target])
        assert refused.value.code == "RULES_TARGET_INVALID" and refused.value.target_files == (target,)


def test_invalid_policy_raises_config_error(tmp_path: Path) -> None:
    _write(tmp_path, ".devkit/config.toml", '[rules]\nexclude = "vendor"\n')
    with pytest.raises(RulesConfigError):
        run_project_rules(tmp_path)


def test_policy_errors_are_returned_in_the_result(tmp_path: Path) -> None:
    _write(tmp_path, ".devkit/config.toml", '[rules.severity_overrides]\nRULE-nope = "warning"\n')
    run = run_project_rules(tmp_path)
    assert [str(e) for e in run.errors] == ["severity override for unknown rule: RULE-nope"] and not run.ok
    assert run.errors[0].code == "RULES_POLICY_INVALID" and run.errors[0].rule_id == "RULE-nope"


def test_load_errors_skip_evaluation(tmp_path: Path) -> None:
    _write(tmp_path, "docs/a.md", BROKEN)
    _write(tmp_path, ".devkit/installation.json", "{not json")
    run = run_project_rules(tmp_path)
    assert run.result.violations == [] and run.result.errors == []
    assert len(run.load_errors) == 1 and "invalid installation receipt" in str(run.load_errors[0])
    assert run.load_errors[0].code == "RULES_LOAD_FAILED"
    assert run.errors == list(run.load_errors) and not run.ok
    with pytest.raises(RulesRunError) as caught:
        run.raise_for_problems()
    assert caught.value.code == "RULES_RUN_FAILED" and caught.value.problems == tuple(run.load_errors)


def test_blocking_violations_and_raise_for_problems_of_a_completed_run(tmp_path: Path) -> None:
    _write(tmp_path, "docs/a.md", BROKEN)
    run = run_project_rules(tmp_path)
    run.raise_for_problems()  # findings are not problems
    assert [v.file for v in run.blocking_violations] == ["docs/a.md"]
    assert run.blocking_violations == run.result.blocking_violations


def test_load_project_rules_collects_load_and_policy_errors(tmp_path: Path) -> None:
    _write(tmp_path, "extra/extra/extra.py", EXTRA_RULE)
    _write(tmp_path, "extra/broken/broken.py", "raise RuntimeError('broken')\n")
    _write(
        tmp_path,
        ".devkit/config.toml",
        '[rules.severity_overrides]\nRULE-nope = "warning"\n[rules.settings.RULE-file-length]\nmax_bytes = 10\n',
    )
    project = load_project_rules(tmp_path, tmp_path / "extra")
    assert project.rules_dir == (tmp_path / "extra").resolve()
    assert "RULE-extra" in [rule.id for rule in project.rules]
    assert [e.code for e in project.load_errors] == ["RULES_LOAD_FAILED"]
    assert [e.rule_id for e in project.policy_errors] == ["RULE-nope"]
    assert project.errors == [*project.load_errors, *project.policy_errors]
    assert project.resolvers["RULE-file-length"].resolve().max_bytes == 10


def test_rules_dir_and_receipt_rules_are_loaded_after_builtins(tmp_path: Path) -> None:
    _write(tmp_path, "extra/extra/extra.py", EXTRA_RULE)
    managed = ".devkit/managed/team/rules/managed/managed.py"
    _write(tmp_path, managed, EXTRA_RULE.replace("RULE-extra", "RULE-managed"))
    write_receipt(
        tmp_path, [{"bundle": "team", "id": "rules", "kind": "rule", "paths": [managed]}], digests(tmp_path, managed)
    )
    run = run_project_rules(tmp_path, rules_dir=tmp_path / "extra")
    ids = [rule.id for rule in run.rules]
    assert ids[-2:] == ["RULE-managed", "RULE-extra"]
    assert run.rules_dir == (tmp_path / "extra").resolve()
    registry = build_project_registry(tmp_path.resolve())
    assert "RULE-extra" not in [rule.id for rule in registry.get_all()]


def test_hygiene_phase_and_fix_are_passed_through(tmp_path: Path) -> None:
    _write(tmp_path, "docs/a.md", "x\n")
    run = run_project_rules(tmp_path, phase=Phase.HYGIENE, fix=True, dry_run=True)
    assert run.context is not None and run.context.phase is Phase.HYGIENE
    assert run.context.fix and run.context.dry_run


def test_snapshot_run_reads_policy_from_the_index(tmp_path: Path) -> None:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    _write(root, "vendor/a.md", BROKEN)
    _write(root, "docs/b.md", BROKEN)
    _write(root, ".devkit/config.toml", '[rules]\nexclude = ["vendor/**"]\n')
    _git(root, "add", "vendor", "docs")
    snapshot = git_snapshot(root, staged=True)
    run = run_project_rules(root, snapshot=snapshot)
    # The exclude is not staged yet, so it does not apply.
    assert _files(run.result.violations) == ["docs/b.md", "vendor/a.md"]
    assert run.workspace_root != root and not run.workspace_root.exists()

    _git(root, "add", ".devkit")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert _files(run.result.violations) == ["docs/b.md"]


def _committed_repo(tmp_path: Path) -> Path:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    _write(root, "docs/a.md", "# A\n")
    _write(root, "docs/b.md", "[a](a.md)\n")
    _git(root, "add", ".")
    _git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "init")
    return root


def test_a_staged_snapshot_matching_the_working_tree_is_evaluated_in_place(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _write(root, "docs/c.md", BROKEN)
    _git(root, "add", "docs/c.md")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root == root and _files(run.result.violations) == ["docs/c.md"]

    # Untracked files outside .devkit/ are visible in place: a link to one resolves.
    _write(root, "docs/d.md", "[e](e.md)\n")
    _git(root, "add", "docs/d.md")
    _write(root, "docs/e.md", "# E\n")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root == root and _files(run.result.violations) == ["docs/c.md"]


def test_a_staged_deletion_checks_the_links_to_it_in_place(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _git(root, "rm", "-q", "docs/a.md")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root == root and _files(run.result.violations) == ["docs/b.md"]


def test_a_partially_staged_snapshot_is_materialized(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _write(root, "docs/c.md", BROKEN)
    _git(root, "add", "docs/c.md")
    _write(root, "docs/c.md", "fixed but not staged\n")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root != root and _files(run.result.violations) == ["docs/c.md"]


def test_a_staged_file_named_in_nfd_on_disk_is_checked_in_place(tmp_path: Path) -> None:
    import unicodedata

    root = _committed_repo(tmp_path)
    # Git lists the name in NFC (core.precomposeUnicode on macOS); the file system may keep it in NFD.
    _write(root, unicodedata.normalize("NFD", "docs/café.md"), BROKEN)
    _git(root, "add", "docs")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert [unicodedata.normalize("NFC", name) for name in _files(run.result.violations)] == [
        unicodedata.normalize("NFC", "docs/café.md")
    ]


def test_a_target_typed_in_another_unicode_normalization_is_checked(tmp_path: Path) -> None:
    import unicodedata

    _write(tmp_path, unicodedata.normalize("NFD", "docs/café.md"), BROKEN)
    for typed in ("NFC", "NFD"):
        run = run_project_rules(tmp_path, targets=[unicodedata.normalize(typed, "docs/café.md")])
        assert len(run.result.violations) == 1, typed


def test_a_sparse_checkout_is_materialized(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _write(root, "README.md", "# R\n")
    _git(root, "add", "README.md")
    _git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "readme")
    _git(root, "sparse-checkout", "set", "--no-cone", "/README.md")
    assert not (root / "docs/a.md").exists()
    _write(root, "README.md", "# R\n[a](docs/a.md)\n")
    _git(root, "add", "README.md")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    # The link resolves in the committed tree, though docs/ is absent from the sparse working tree.
    assert run.workspace_root != root and run.result.violations == []


def test_an_assume_unchanged_entry_is_materialized(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _git(root, "update-index", "--assume-unchanged", "docs/a.md")
    # The working copy differs from the index, but Git's diff no longer reports it.
    _write(root, "docs/a.md", "[x](missing.md)\n")
    _write(root, "docs/c.md", "# C\n")
    _git(root, "add", "docs/c.md")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root != root


def test_snapshot_without_changes_checks_nothing(tmp_path: Path) -> None:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.context is None and run.ok


def test_snapshot_argument_validation(tmp_path: Path) -> None:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    snapshot = git_snapshot(root, staged=True)
    with pytest.raises(ValueError, match="do not pass targets"):
        run_project_rules(root, snapshot=snapshot, targets=["a.md"])
    with pytest.raises(ValueError, match="cannot apply fixes"):
        run_project_rules(root, snapshot=snapshot, fix=True)
    with pytest.raises(ValueError, match="snapshot was taken from"):
        run_project_rules(tmp_path, snapshot=snapshot)


TODO_RULE = """from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class TodoRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-todo", name="todo", description="todo")

    def check(self, ctx: RuleContext) -> list[Violation]:
        return [Violation(self.id, f, 1, "TODO") for f in ctx.changed_files if f.endswith(".md") and "TODO" in ctx.cache.read_text(f)]
"""


def test_snapshot_rules_dir_is_read_from_the_snapshot(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo").resolve()
    _write(root, "rules/todo/todo.py", TODO_RULE)
    _write(root, "notes.md", "TODO\n")
    _git(root, "add", ".")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True), rules_dir=root / "rules")
    assert [v.rule_id for v in run.result.violations] == ["RULE-todo"]

    # An unstaged edit of the rule does not change the gate.
    _write(root, "rules/todo/todo.py", TODO_RULE.replace('if "TODO" in', 'if "never" in'))
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True), rules_dir=root / "rules")
    assert [v.rule_id for v in run.result.violations] == ["RULE-todo"]


def test_snapshot_rules_dir_outside_the_repository_or_untracked_is_refused(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo").resolve()
    _write(root, "notes.md", "x\n")
    _write(root, "local-rules/todo/todo.py", TODO_RULE)
    _write(tmp_path, "outside/todo/todo.py", TODO_RULE)
    _git(root, "add", "notes.md")
    snapshot = git_snapshot(root, staged=True)
    with pytest.raises(RulesDirError, match="outside the repository"):
        run_project_rules(root, snapshot=snapshot, rules_dir=tmp_path / "outside")
    with pytest.raises(RulesDirError, match="not in the staged snapshot"):
        run_project_rules(root, snapshot=snapshot, rules_dir=root / "local-rules")


def test_directory_targets_skip_symlinks_that_leave_the_workspace(tmp_path: Path) -> None:
    root = (tmp_path / "ws").resolve()
    _write(root, "docs/a.md", BROKEN)
    _write(tmp_path, "outside.md", BROKEN)
    (root / "docs/out.md").symlink_to(tmp_path / "outside.md")
    run = run_project_rules(root, targets=["docs"])
    assert _files(run.result.violations) == ["docs/a.md"]
    with pytest.raises(TargetError, match="symlink that resolves outside"):
        run_project_rules(root, targets=["docs/out.md"])


def test_directory_symlink_targets_resolving_outside_are_refused(tmp_path: Path) -> None:
    root = (tmp_path / "ws").resolve()
    _write(root, "README.md", "x\n")
    _write(tmp_path, "out/a.md", BROKEN)
    (root / "linkdir").symlink_to("../out")
    for target in ["linkdir", str(root / "linkdir")]:
        with pytest.raises(TargetError, match="symlink that resolves outside") as refused:
            run_project_rules(root, targets=[target])
        assert refused.value.code == "RULES_TARGET_INVALID"


def test_whole_workspace_runs_skip_git_ignored_and_devkit_files(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo").resolve()
    _write(root, ".gitignore", "venv/\n")
    _write(root, "venv/lib/doc.md", BROKEN)
    _write(root, ".devkit/managed/team/guide.md", "[s](wrong/setup.md)\n")
    _write(root, "docs/setup.md", "x\n")
    run = run_project_rules(root, fix=True)
    assert run.result.violations == [] and run.ok
    assert (root / ".devkit/managed/team/guide.md").read_text() == "[s](wrong/setup.md)\n"


def test_snapshot_deletions_recheck_files_linking_to_them(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo").resolve()
    _write(root, "docs/target.md", "# Target\n")
    _write(root, "docs/index.md", "[t](target.md)\n")
    _write(root, "docs/other.md", "[readme](../README.md)\n")
    _write(root, "guide.md", "[folder](docs/)\n")
    _git(root, "add", ".")
    _git(root, "commit", "-q", "-m", "docs")
    _git(root, "rm", "-q", "docs/target.md")
    snapshot = git_snapshot(root, staged=True)
    assert snapshot.changed == () and snapshot.deleted == ("docs/target.md",)
    run = run_project_rules(root, snapshot=snapshot)
    assert run.context is not None and sorted(run.context.changed_files) == ["docs/index.md", "guide.md"]
    assert [(v.rule_id, v.file) for v in run.result.violations] == [("RULE-markdown-link", "docs/index.md")]


def test_rules_see_the_snapshot_they_evaluate(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo").resolve()
    _write(root, "a.md", "a\n")
    _write(root, "gone.md", "x\n")
    _git(root, "add", ".")
    _git(root, "commit", "-q", "-m", "base")
    _write(root, "a.md", "changed\n")
    _git(root, "rm", "-q", "gone.md")
    _git(root, "add", "a.md")
    snapshot = git_snapshot(root, staged=True)
    run = run_project_rules(root, snapshot=snapshot)
    assert run.context is not None and run.context.snapshot is snapshot
    assert snapshot.mode == "staged" and snapshot.changed == ("a.md",) and snapshot.deleted == ("gone.md",)
    assert run_project_rules(root).context.snapshot is None  # type: ignore[union-attr]


def test_snapshot_policy_ignores_personal_language(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _write(root, ".devkit/config.toml", '[rules]\nexclude = ["vendor/**"]\n')
    _write(root, ".devkit/.gitignore", "/config.local.toml\n/transient/\n/managed/\n")
    _write(root, "docs/a.md", BROKEN)
    _git(root, "add", ".")
    before = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    _write(root, ".devkit/config.local.toml", '[bundles.response-style.variables]\nlanguage="ko"\n')
    after = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert _files(before.result.violations) == _files(after.result.violations)
    assert before.config == after.config


MANAGED_RULE = """from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class ManagedRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-managed", name="managed", description="flags every changed file")

    def check(self, ctx: RuleContext) -> list[Violation]:
        return [Violation(self.id, path, 1, "seen") for path in ctx.changed_files]
"""
MANAGED_PATH = ".devkit/managed/team/rules/managed/managed.py"


def _installed_repo(tmp_path: Path, *, ignore: str) -> Path:
    """A committed repository with one synchronized rule and a tracked ``[rules]`` entry for it.

    ``ignore`` is the ``.gitignore`` body; the receipt is written to the working tree only.
    """
    root = _committed_repo(tmp_path)
    _write(root, ".gitignore", ignore)
    _write(root, ".devkit/config.toml", '[rules.severity_overrides]\nRULE-managed = "warning"\n')
    _write(root, MANAGED_PATH, MANAGED_RULE)
    _git(root, "add", ".gitignore", ".devkit/config.toml")
    _git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "install")
    write_receipt(
        root, [{"bundle": "team", "id": "rules", "kind": "rule", "paths": [MANAGED_PATH]}], digests(root, MANAGED_PATH)
    )
    return root


def test_a_materialized_snapshot_reads_an_ignored_receipt_from_the_working_tree(tmp_path: Path) -> None:
    root = _installed_repo(tmp_path, ignore="/.devkit/installation.json\n/.devkit/managed/\n")
    _write(root, "docs/c.md", "# C\n")
    _git(root, "add", "docs/c.md")
    _write(root, "docs/a.md", "# A unstaged\n")  # an unstaged edit: the snapshot is materialized

    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root != root
    assert run.errors == [] and run.load_errors == ()
    assert [(v.rule_id, v.file) for v in run.result.violations] == [("RULE-managed", "docs/c.md")]

    _git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "c")
    ci = run_project_rules(root, snapshot=git_snapshot(root, staged=False, base="HEAD~1"))
    assert ci.errors == [] and [(v.rule_id, v.file) for v in ci.result.violations] == [("RULE-managed", "docs/c.md")]


def _unknown_rules(run: ProjectRun) -> list[str | None]:
    return [getattr(error, "rule_id", None) for error in run.errors]


def test_a_tracked_receipt_is_read_from_the_snapshot(tmp_path: Path) -> None:
    root = _installed_repo(tmp_path, ignore="/.devkit/managed/\n")
    installed = (root / ".devkit/installation.json").read_text()
    write_receipt(root, [])
    _git(root, "add", ".devkit/installation.json")
    _write(root, ".devkit/installation.json", installed)  # unstaged: the staged receipt has no rule
    _write(root, "docs/c.md", "# C\n")
    _git(root, "add", "docs/c.md")

    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root != root and _unknown_rules(run) == ["RULE-managed"]

    _git(root, "add", ".devkit/installation.json")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.errors == [] and [v.rule_id for v in run.result.violations] == ["RULE-managed", "RULE-managed"]


def test_an_untracked_receipt_that_is_not_ignored_must_be_staged(tmp_path: Path) -> None:
    root = _installed_repo(tmp_path, ignore="/.devkit/managed/\n")
    _write(root, "docs/c.md", "# C\n")
    _git(root, "add", "docs/c.md")

    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root != root and _unknown_rules(run) == ["RULE-managed"]

    _git(root, "add", ".devkit/installation.json")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.errors == [] and "RULE-managed" in [v.rule_id for v in run.result.violations]


IGNORED_RECEIPT = "/.devkit/installation.json\n/.devkit/managed/\n"


def test_the_commit_index_decides_whether_the_receipt_is_ignored(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _installed_repo(tmp_path, ignore=IGNORED_RECEIPT)
    _git(root, "add", "-f", ".devkit/installation.json")  # tracked in Git's own index only
    _write(root, "docs/c.md", "# C\n")
    _write(root, "docs/a.md", "# A unstaged\n")
    git_dir = root / ".git"
    commit_index = str(git_dir / "commit-index")  # the temporary index of ``git commit docs/c.md``
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_INDEX_FILE": commit_index}
    subprocess.run(["git", "-C", str(root), "read-tree", "HEAD"], check=True, env=env)
    subprocess.run(["git", "-C", str(root), "add", "docs/c.md"], check=True, env=env)
    monkeypatch.delenv("GIT_INDEX_FILE", raising=False)
    monkeypatch.setenv(COMMIT_INDEX_VARIABLE, commit_index)

    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root != root and run.errors == []
    assert [(v.rule_id, v.file) for v in run.result.violations] == [("RULE-managed", "docs/c.md")]


def test_a_receipt_removed_from_the_index_and_ignored_is_supplied(tmp_path: Path) -> None:
    root = _installed_repo(tmp_path, ignore=IGNORED_RECEIPT)
    _git(root, "add", "-f", ".devkit/installation.json")
    _git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "track the receipt")
    _git(root, "rm", "-q", "--cached", ".devkit/installation.json")
    _write(root, "docs/a.md", "# A unstaged\n")

    snapshot = git_snapshot(root, staged=True)
    assert snapshot.deleted == (".devkit/installation.json",)
    run = run_project_rules(root, snapshot=snapshot)
    assert run.workspace_root != root and run.errors == []


def test_a_symlinked_ignored_receipt_is_supplied_only_inside_the_work_tree(tmp_path: Path) -> None:
    root = _installed_repo(tmp_path, ignore=IGNORED_RECEIPT)
    receipt = root / ".devkit/installation.json"
    inside = root / ".devkit/managed/receipt.json"
    receipt.rename(inside)
    receipt.symlink_to("managed/receipt.json")
    _write(root, "docs/c.md", "# C\n")
    _git(root, "add", "docs/c.md")
    _write(root, "docs/a.md", "# A unstaged\n")

    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert run.workspace_root != root and run.errors == []

    outside = tmp_path / "receipt.json"
    inside.rename(outside)
    receipt.unlink()
    receipt.symlink_to(outside)
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True))
    assert _unknown_rules(run) == ["RULE-managed"]


PYTHON_RULE = """from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class PythonRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-python", name="python", description="scans every Python file", inputs={inputs})

    def check(self, ctx: RuleContext) -> list[Violation]:
        return [Violation(self.id, "src/seeded.py", 1, "seeded")]  # whatever the targets, like a workspace scan
"""


def test_explicit_targets_skip_a_declared_rule_none_of_them_matches(tmp_path: Path) -> None:
    _write(tmp_path, "extra/python/__init__.py", PYTHON_RULE.format(inputs='("**/*.py",)'))
    _write(tmp_path, "docs/a.md", "# A\n")
    _write(tmp_path, "src/seeded.py", "x = 1\n")
    _write(tmp_path, "src/other.py", "y = 2\n")
    rules = tmp_path / "extra"

    docs = run_project_rules(tmp_path, targets=["docs/a.md"], rules_dir=rules)
    assert docs.skipped == ["RULE-python"] and docs.result.violations == [] and docs.ok
    other = run_project_rules(tmp_path, targets=["docs/a.md", "src/other.py"], rules_dir=rules)
    assert other.skipped == [] and [v.file for v in other.result.violations] == ["src/seeded.py"]
    whole = run_project_rules(tmp_path, rules_dir=rules)
    assert whole.skipped == [] and [v.file for v in whole.result.violations] == ["src/seeded.py"]


def test_a_snapshot_gate_skips_a_declared_rule_for_documentation_changes(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _write(root, "rules/python/__init__.py", PYTHON_RULE.format(inputs='("**/*.py",)'))
    _git(root, "add", "rules")
    _git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "rules")
    _write(root, "docs/c.md", "# C\n")
    _git(root, "add", "docs/c.md")
    run = run_project_rules(root, snapshot=git_snapshot(root, staged=True), rules_dir=root / "rules")
    assert run.skipped == ["RULE-python"] and run.result.violations == []


def test_a_snapshot_gate_evaluates_a_declared_rule_for_deletion_only_changes(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _write(root, "rules/python/__init__.py", PYTHON_RULE.format(inputs='("**/*.py",)'))
    _write(root, "src/a.py", "x = 1\n")
    _git(root, "add", "rules", "src/a.py")
    _git(root, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "setup")
    _git(root, "rm", "src/a.py")
    snapshot = git_snapshot(root, staged=True)
    assert snapshot.changed == () and snapshot.deleted == ("src/a.py",)
    run = run_project_rules(root, snapshot=snapshot, rules_dir=root / "rules")
    assert run.skipped == [] and [v.rule_id for v in run.result.violations] == ["RULE-python"]


def test_a_malformed_inputs_declaration_is_a_loading_error(tmp_path: Path) -> None:
    _write(tmp_path, "extra/python/__init__.py", PYTHON_RULE.format(inputs='["**/*.py"]'))
    run = run_project_rules(tmp_path, targets=["extra"], rules_dir=tmp_path / "extra")
    [problem] = run.load_errors
    assert problem.code == "RULES_LOAD_FAILED" and "RULE-python: inputs must be None or a non-empty tuple" in str(
        problem
    )


@pytest.mark.parametrize("snapshot_mode,materialized", [("staged", False), ("staged", True), ("ci", True)])
def test_snapshot_borrows_origin_facts_read_only(
    tmp_path: Path, monkeypatch, snapshot_mode: str, materialized: bool
) -> None:
    import ast

    from devkit_agt.features.rules import FactsDependency, FileFactsDescriptor, FileFactsSource
    from devkit_agt.features.rules.services.builtins.base import BaseRule
    from devkit_agt.features.rules.services.registry import RuleRegistry
    from devkit_agt.features.rules.usecases import project

    root = init_repo(tmp_path / "repo")
    _write(root, ".gitignore", ".devkit/transient/\n")
    _write(root, "value.py", "value=1\n")
    (root / ".devkit/transient").mkdir(parents=True)
    _git(root, "add", ".")

    def extract(source: FileFactsSource) -> int:
        statement = source.get_python_ast().body[0]
        assert isinstance(statement, ast.Assign) and isinstance(statement.value, ast.Constant)
        assert type(statement.value.value) is int
        return statement.value.value

    def decode(value):
        assert type(value) is int
        return value

    descriptor = FileFactsDescriptor(
        "RULE-snapshot-probe",
        1,
        (FactsDependency("probe", b"v1"),),
        extract,
        lambda value: value,
        decode,
    )

    class ProbeRule(BaseRule):
        def __init__(self):
            super().__init__(id="RULE-snapshot-probe", name="probe", description="probe", inputs=("**/*.py",))

        def check(self, ctx):
            assert ctx.cache.get_file_facts("value.py", descriptor) == 1
            return []

    def registry(*args, **kwargs):
        result = RuleRegistry()
        result.register(ProbeRule())
        return result

    monkeypatch.setattr(project, "build_project_registry", registry)
    assert run_project_rules(root).ok
    memo = root / ".devkit/transient/rules/facts/RULE-snapshot-probe.json"
    original = memo.read_bytes()
    stamp = memo.stat().st_mtime_ns
    if snapshot_mode == "ci":
        _git(root, "commit", "-q", "-m", "probe source")
        snapshot = git_snapshot(root, staged=False, base="HEAD~1")
    else:
        snapshot = git_snapshot(root, staged=True)
    if materialized:
        _write(root, "value.py", "value=9\n")
    monkeypatch.setattr(WorkspaceCache, "get_python_ast", lambda *args: pytest.fail("snapshot memo hit parsed AST"))
    run = run_project_rules(root, snapshot=snapshot)
    assert run.ok
    assert (run.workspace_root != root) == materialized
    assert memo.read_bytes() == original and memo.stat().st_mtime_ns == stamp
    assert run.context is not None
    assert not run.context.cache._file_facts.writer


@pytest.mark.contract("CAP-GOV-rules-engine#persistence-authority")
def test_dry_project_check_does_not_enable_facts_writer(tmp_path: Path) -> None:
    (tmp_path / ".devkit/transient").mkdir(parents=True)
    run = run_project_rules(tmp_path, dry_run=True)
    assert run.context is not None
    assert not run.context.cache._file_facts.writer


@pytest.mark.contract("CAP-GOV-rule-authoring#executing-provenance")
def test_snapshot_facts_match_executing_helper_and_source_bytes(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo")
    _write(root, ".gitignore", ".devkit/transient/\n")
    (root / ".devkit/transient").mkdir(parents=True)
    _write(root, "one.py", "value=1\n")
    helper = """from devkit_agt.features.rules import capture_facts_dependency
FACTOR = 1
SOURCE = capture_facts_dependency("probe.helper", __file__, module_name=__name__)
"""
    rule = """from devkit_agt.features.rules import FileFactsDescriptor, Violation, capture_facts_dependency
from devkit_agt.features.rules.services.builtins.base import BaseRule
from .helper import FACTOR, SOURCE

def extract(source):
    return source.get_python_ast().body[0].value.value * FACTOR

FACTS = FileFactsDescriptor("RULE-helper-probe", 1,
    (capture_facts_dependency("probe.rule", __file__, module_name=__name__), SOURCE),
    extract, lambda value: value, lambda value: value)

class ProbeRule(BaseRule):
    def __init__(self):
        super().__init__(id="RULE-helper-probe", name="probe", description="probe", inputs=("**/*.py",))
    def check(self, ctx):
        value = ctx.cache.get_file_facts("one.py", FACTS)
        return [Violation(self.id, "one.py", 1, str(value))]
"""
    _write(root, "rules/probe/helper.py", helper)
    _write(root, "rules/probe/rule.py", rule)
    host = run_project_rules(root, rules_dir=root / "rules")
    assert [v.message for v in host.result.violations] == ["1"]
    memo = root / ".devkit/transient/rules/facts/RULE-helper-probe.json"
    original = memo.read_bytes()
    _write(root, "rules/probe/helper.py", helper.replace("FACTOR = 1", "FACTOR = 2"))
    _git(root, "add", ".")
    snapshot = git_snapshot(root, staged=True)
    _write(root, "one.py", "value=9\n")
    _write(root, "rules/probe/helper.py", helper.replace("FACTOR = 1", "FACTOR = 9"))
    _write(root, "rules/probe/rule.py", rule.replace(" * FACTOR", " * 100"))
    enabled = run_project_rules(root, snapshot=snapshot, rules_dir=root / "rules")
    disabled = run_project_rules(root, snapshot=snapshot, rules_dir=root / "rules", facts_enabled=False)
    assert not enabled.errors and not disabled.errors
    assert [v.to_dict() for v in enabled.result.violations] == [v.to_dict() for v in disabled.result.violations]
    assert [v.message for v in enabled.result.violations] == ["2"]
    assert memo.read_bytes() == original


def test_a_directory_target_spelled_in_another_case_checks_its_files(tmp_path: Path) -> None:
    root = _committed_repo(tmp_path)
    _write(root, "docs/c.md", BROKEN)
    _git(root, "add", "docs")
    if not (root / "DOCS").is_dir():
        pytest.skip("needs a case-insensitive file system")
    for typed in ("DOCS", "Docs/", str(root / "Docs")):
        run = run_project_rules(root, targets=[typed])
        assert _files(run.result.violations) == ["docs/c.md"], typed
    assert expand_targets(root, WorkspaceCache(root), ["DOCS/C.md"]) == ["docs/c.md"]
