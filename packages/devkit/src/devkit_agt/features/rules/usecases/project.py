"""Run a project's rules the way every caller must: one assembly of config, registry and context.

``devkit rules check``/``fix``, the ``rules-check`` commit gate and the workflow
engine's ``lint-clean`` check all evaluate a project through
``run_project_rules``, so project policy (``[rules]`` in ``.devkit/config.toml``,
including ``exclude``), the synchronized rules recorded in the receipt and the
Git snapshot handling cannot differ between them. Callers render the returned
``ProjectRun`` and choose their own exit semantics. ``load_project_rules`` is
the loading half on its own (policy, rules and policy validation, no
evaluation), used by ``devkit rules phases``/``explain``.
"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from devkit.advisory import AdvisoryError
from devkit_core.base.usecase import BaseUseCase
from devkit_core.core.paths import display_path

from devkit_agt.features.rules.models.config import RulesConfig
from devkit_agt.features.rules.models.contracts import Phase, Rule, RuleContext, Violation, rule_file
from devkit_agt.features.rules.models.errors import (
    ChangeEvidenceNotice,
    NoneActiveNotice,
    RuleProblem,
    RulesDirError,
    RulesRunError,
)
from devkit_agt.features.rules.models.markdown import local_target
from devkit_agt.features.rules.models.phases import (
    PhaseEntry,
    effective_phase,
    promotion_notices,
    resolve_phases,
    runs_in_phase,
)
from devkit_agt.features.rules.models.policy import validate_policy
from devkit_agt.features.rules.models.settings import SettingsResolver
from devkit_agt.features.rules.models.snapshot import Snapshot
from devkit_agt.features.rules.repositories.config import load_rules_config
from devkit_agt.features.rules.repositories.discovery import resolve_managed_rules
from devkit_agt.features.rules.repositories.workspace.cache import WorkspaceCache
from devkit_agt.features.rules.repositories.workspace.snapshot import (
    matches_working_tree,
    materialize_snapshot,
    supply_ignored_receipt,
)
from devkit_agt.features.rules.services.builtins.base import guide_path
from devkit_agt.features.rules.services.changes import refresh_context_changes
from devkit_agt.features.rules.services.evaluator import EvaluationResult, evaluate_rules
from devkit_agt.features.rules.services.registry import RuleRegistry, default_rule_registry
from devkit_agt.features.rules.services.targets import expand_targets, normalized_change_targets

SNAPSHOT_PREFIX = "devkit-rules-snapshot-"


@dataclass(frozen=True)
class ProjectRules:
    """A project's ``[rules]`` policy and loaded rules, validated against each other.

    ``load_errors`` are rule loading failures (an invalid receipt, a missing or
    drifted synchronized rule, a rule package that fails to import);
    ``policy_errors`` are ``[rules]`` entries that cannot apply to the loaded
    rules and malformed ``inputs`` declarations (``RULES_DEFINITION_INVALID``).
    ``resolvers`` are the settings resolvers of the rules whose settings
    type-check.
    """

    config: RulesConfig
    registry: RuleRegistry
    rules_dir: Path | None
    load_errors: tuple[RuleProblem, ...]
    policy_errors: tuple[RuleProblem, ...]
    resolvers: dict[str, SettingsResolver]

    @property
    def rules(self) -> list[Rule]:
        return self.registry.get_all()

    @property
    def errors(self) -> list[RuleProblem]:
        """Load errors followed by policy errors."""
        return [*self.load_errors, *self.policy_errors]


class LoadProjectRulesUseCase(BaseUseCase):
    """Application entrypoint for load project rules."""

    def execute(self, root: Path, rules_dir: Path | None = None, *, source_root: Path | None = None) -> ProjectRules:
        """Read the ``[rules]`` policy of ``root``, load its rules and validate the policy against them.

        The rules are those of ``build_project_registry``. Raises
        ``RulesConfigError`` (``RULES_CONFIG_INVALID``) for an invalid ``[rules]``
        table and the core ``ConfigError`` for an unreadable config file; loading
        and policy problems are collected, not raised.
        """
        config = load_rules_config(root)
        rules_path = rules_dir.resolve() if rules_dir is not None else None
        registry = build_project_registry(root, rules_dir=rules_path, source_root=source_root)
        resolvers, policy_errors = validate_policy(
            registry.get_all(),
            phase_overrides=config.phase_overrides,
            severity_overrides=config.severity_overrides,
            settings=config.settings,
        )
        return ProjectRules(
            config=config,
            registry=registry,
            rules_dir=rules_path,
            load_errors=tuple(registry.errors),
            policy_errors=tuple(policy_errors),
            resolvers=resolvers,
        )


load_project_rules = LoadProjectRulesUseCase().execute


def _source(rule: Rule, root: Path) -> str | None:
    """The file defining ``rule``: workspace-relative when it lies inside ``root``, else absolute (both resolved)."""
    path = rule_file(rule)
    return display_path(path.resolve(), root.resolve()) if path is not None else None


@dataclass(frozen=True)
class ProjectRun:
    """Everything one evaluation produced.

    ``workspace_root`` is the resolved directory the rules ran in; for a Git
    snapshot that is the temporary directory the tree was materialized into,
    which no longer exists when the run is returned. ``load_errors`` are rule
    loading failures (an invalid receipt, a missing or drifted synchronized
    rule, a rule package that fails to import); when there are any, no rule is
    evaluated. ``result.errors`` are policy and rule execution errors.
    ``context`` is ``None`` when there was nothing to evaluate (empty targets).
    ``whole_workspace`` is ``False`` when explicit or snapshot targets limited
    the run. ``guides`` maps rule IDs to their guide documents, resolved while
    the workspace existed. ``skipped`` lists the rules the explicit targets
    could not affect (``EvaluationResult.skipped``).
    """

    workspace_root: Path
    phase: Phase
    config: RulesConfig
    registry: RuleRegistry
    rules_dir: Path | None
    context: RuleContext | None
    result: EvaluationResult
    load_errors: tuple[RuleProblem, ...] = ()
    whole_workspace: bool = True
    guides: Mapping[str, Path] = field(default_factory=dict)

    @property
    def rules(self) -> list[Rule]:
        return self.registry.get_all()

    @property
    def active_rules(self) -> list[Rule]:
        """The loaded rules active in the run's phase (after phase overrides), whether or not target scoping skipped
        them; none while loading failed, since no rule is evaluated then."""
        if self.load_errors:
            return []
        return [
            r
            for r in self.rules
            if runs_in_phase(effective_phase(r, self.config.phase_overrides), self.phase)
            and not (self.phase is Phase.HYGIENE and getattr(r, "change_scope", False))
        ]

    @property
    def errors(self) -> list[RuleProblem]:
        """Load errors followed by evaluation errors; any of them means the run could not complete."""
        return [*self.load_errors, *self.result.errors]

    @property
    def blocking_violations(self) -> list[Violation]:
        """Unfixed error-severity violations: the findings that fail the run."""
        return self.result.blocking_violations

    @property
    def skipped(self) -> list[str]:
        """IDs of the rules the run did not evaluate because no explicit target matched their declared ``inputs``."""
        return self.result.skipped

    @property
    def transitions(self) -> list[PhaseEntry]:
        """Phase entries whose remaining counts this run measured.

        Empty when the run could not complete or did not cover the whole
        workspace: violations counted over selected files say nothing about
        the rest, so ``remaining=0`` would wrongly report a transition as ready.
        """
        if self.errors or not self.whole_workspace:
            return []
        return resolve_phases(self.rules, self.config.phase_overrides)

    @property
    def notices(self) -> list[AdvisoryError]:
        """Notices of a completed run: ``RULES_NONE_ACTIVE`` when no rule is active in its phase, so its pass checked
        nothing, and, for a whole-workspace run, ``RULES_PROMOTION_READY`` (see ``transitions``)."""
        notices: list[AdvisoryError] = [
            ChangeEvidenceNotice(o.reason, target_files=[o.rule_id])
            for o in self.result.omissions
            if o.code == ChangeEvidenceNotice.code
        ]
        if not self.errors and not self.active_rules:
            notices.append(
                NoneActiveNotice(f"no rule is active in the {self.phase.value} phase; the run checked nothing")
            )
        entries = self.transitions
        if entries:
            sources = {rule.id: path for rule in self.rules if (path := _source(rule, self.workspace_root))}
            notices.extend(promotion_notices(entries, self.phase, self.result.violations, sources))
        return notices

    @property
    def ok(self) -> bool:
        """Whether the run completed without problems and no blocking violation remains."""
        return not self.load_errors and self.result.ok

    def raise_for_problems(self) -> None:
        """Raise ``RulesRunError`` (``RULES_RUN_FAILED``) carrying ``errors`` when the run could not complete."""
        if self.errors:
            raise RulesRunError(self.errors)


def build_project_registry(
    workspace_root: Path, *, rules_dir: Path | None = None, source_root: Path | None = None
) -> RuleRegistry:
    """Built-in rules, then rule assets recorded by ``devkit sync``, then ``rules_dir``.

    ``source_root`` is the working tree behind a Git snapshot: Git-ignored
    managed rule files are read from there when they match the receipt.
    Loading problems are collected in the registry's ``errors``.
    """
    registry = default_rule_registry()
    managed = resolve_managed_rules(workspace_root, source_root=source_root)
    registry.errors.extend(managed.errors)
    registry.discover_from_packages(managed.packages)
    if rules_dir is not None:
        registry.discover_from_dir(rules_dir)
    return registry


def _run(
    workspace_root: Path,
    *,
    targets: Sequence[str | Path] | None,
    expand: bool,
    phase: Phase,
    fix: bool,
    dry_run: bool,
    rules_dir: Path | None,
    source_root: Path | None,
    snapshot: Snapshot | None = None,
    facts_enabled: bool = True,
) -> ProjectRun:
    cache = WorkspaceCache(
        workspace_root,
        git_filter=source_root is None,
        facts_root=source_root or workspace_root,
        facts_enabled=facts_enabled,
        facts_writer=snapshot is None and not dry_run,
        facts_prune=targets is None and snapshot is None,
    )
    project = load_project_rules(workspace_root, rules_dir, source_root=source_root)
    config = project.config

    # ``RuleContext`` reads an empty ``changed_files`` as "every file", so an
    # explicit selection that names no file must skip evaluation instead.
    if targets is None:
        changed: list[str] = []
        has_work = True
    else:
        changed = expand_targets(workspace_root, cache, targets) if expand else [Path(t).as_posix() for t in targets]
        has_work = bool(changed or (snapshot is not None and bool(snapshot.deleted)))
    context: RuleContext | None = None
    change_only = (
        not has_work
        and bool(targets)
        and phase is Phase.LINTER
        and any(getattr(rule, "change_scope", False) for rule in project.rules)
    )
    if has_work or change_only:
        # Targets are already workspace-relative (``expand_targets`` or the snapshot's diff).
        context = RuleContext(
            workspace_root=workspace_root,
            changed_files=changed,
            phase=phase,
            fix=fix,
            dry_run=dry_run,
            cache=cache,
            rules_dir=project.rules_dir,
            phase_overrides=dict(config.phase_overrides),
            severity_overrides=dict(config.severity_overrides),
            rule_settings=dict(config.settings),
            exclude=config.exclude,
            snapshot=snapshot,
        )

    if context is not None and targets is not None:
        context.change_targets = normalized_change_targets(workspace_root, targets) if expand else tuple(changed)
        if change_only:
            context.has_targets = True
    result = EvaluationResult()
    if context is not None and not project.load_errors:
        if phase is Phase.LINTER and any(getattr(rule, "change_scope", False) for rule in project.rules):
            refresh_context_changes(context)
        if change_only:
            selected = [rule for rule in project.rules if getattr(rule, "change_scope", False)]
            ids = {rule.id for rule in selected}
            context.phase_overrides = {k: v for k, v in context.phase_overrides.items() if k in ids}
            context.severity_overrides = {k: v for k, v in context.severity_overrides.items() if k in ids}
            context.rule_settings = {k: v for k, v in context.rule_settings.items() if k in ids}
            result = (
                EvaluationResult(errors=list(project.policy_errors))
                if project.policy_errors
                else evaluate_rules(context, selected)
            )
            result.skipped.extend(
                rule.id
                for rule in project.rules
                if rule.id not in ids and runs_in_phase(effective_phase(rule, config.phase_overrides), phase)
            )
        else:
            result = evaluate_rules(context, project.rules)
        if not result.errors:
            cache.flush_file_facts()
    return ProjectRun(
        workspace_root=workspace_root,
        phase=phase,
        config=config,
        registry=project.registry,
        rules_dir=project.rules_dir,
        context=context,
        result=result,
        load_errors=project.load_errors,
        whole_workspace=targets is None,
        guides={rule.id: path for rule in project.rules if (path := guide_path(rule)) is not None},
    )


class RunProjectRulesUseCase(BaseUseCase):
    """Application entrypoint for run project rules."""

    def execute(
        self,
        root: Path,
        *,
        targets: Sequence[str | Path] | None = None,
        snapshot: Snapshot | None = None,
        phase: Phase = Phase.LINTER,
        fix: bool = False,
        dry_run: bool = False,
        rules_dir: Path | None = None,
        facts_enabled: bool = True,
    ) -> ProjectRun:
        """Load the project's rule policy and rules, then evaluate them.

        ``root`` is the project working tree. The ``[rules]`` policy comes from
        ``root/.devkit/config.toml`` and the rules are the built-ins, then the
        rule assets recorded in the installation receipt, then the plugin packages
        under ``rules_dir``.

        ``targets`` selects what is checked: ``None`` checks the whole workspace;
        otherwise each entry is a file or directory (relative to ``root`` or
        absolute inside it) and directories expand to the files under them. An
        empty selection checks nothing. ``[rules] exclude`` applies either way.
        With explicit targets or in a snapshot run, a rule declaring ``inputs``
        that no target or deleted path matches is skipped (``ProjectRun.skipped``,
        ``evaluate_rules``); whole-workspace runs evaluate every rule.

        With ``snapshot`` (from ``git_snapshot(root, ...)``) the snapshot's tree is
        materialized into a temporary directory that becomes the workspace: the
        policy, the receipt and tracked rules come from the snapshot (a receipt
        ``root`` Git-ignores, which no snapshot can hold, comes from ``root``:
        ``supply_ignored_receipt``), Git-ignored
        managed rule copies come from ``root`` when they match the receipt's hash,
        and the snapshot's changed files are the targets, together with the
        Markdown files whose links point at a path the snapshot deletes. ``rules_dir`` must lie
        inside the repository and is read from the snapshot (``RulesDirError``
        otherwise), so unstaged rule edits cannot change the result. A snapshot
        run cannot take ``targets`` or ``fix``, and ``snapshot`` must come from
        ``root``; violating that contract is a programming error (``ValueError``).
        A staged snapshot whose tracked files all match the working tree and with
        no untracked file under ``.devkit/`` (``matches_working_tree``), run without
        ``rules_dir``, is evaluated in place on the same targets: nothing is
        materialized, so the cost follows what the commit changes, and untracked
        files elsewhere are visible to the rules.

        Raises ``RulesConfigError`` (``RULES_CONFIG_INVALID``) for an invalid ``[rules]``
        table, ``TargetError`` (``RULES_TARGET_INVALID``) for an invalid explicit
        target, ``RulesDirError`` (``RULES_DIR_INVALID``) and ``SnapshotError``
        (``RULES_SNAPSHOT_FAILED``) when the snapshot cannot be materialized. Rule
        loading problems (``RuleLoadError``) are returned in ``load_errors``;
        policy problems (``PolicyError``, ``SettingsError``, ``RuleDefinitionError``) and rule execution
        errors (``RuleExecutionError``) in ``result.errors``.
        """
        if snapshot is None:
            return _run(
                root.resolve(),
                targets=targets,
                expand=True,
                phase=phase,
                fix=fix,
                dry_run=dry_run,
                rules_dir=rules_dir,
                source_root=None,
                facts_enabled=facts_enabled,
            )
        if targets is not None:
            raise ValueError("a snapshot run checks the snapshot's changed files; do not pass targets")
        if fix:
            raise ValueError("a snapshot run cannot apply fixes")
        if snapshot.root != root.resolve():
            raise ValueError(f"snapshot was taken from {snapshot.root}, not {root.resolve()}")
        if rules_dir is None and matches_working_tree(snapshot):
            # The working tree holds the staged tree: evaluate there, without writing the whole tree out.
            workspace = snapshot.root
            return _run(
                workspace,
                targets=snapshot_targets(snapshot, workspace, git_filter=True),
                expand=False,
                phase=phase,
                fix=False,
                dry_run=False,
                rules_dir=None,
                source_root=None,
                facts_enabled=facts_enabled,
                snapshot=snapshot,
            )
        rules_rel = _snapshot_rules_dir(snapshot, rules_dir)
        with tempfile.TemporaryDirectory(prefix=SNAPSHOT_PREFIX) as directory:
            workspace = Path(directory).resolve()
            materialize_snapshot(snapshot, workspace)
            supply_ignored_receipt(snapshot, workspace)
            snapshot_rules = None
            if rules_rel is not None:
                snapshot_rules = workspace / rules_rel
                if not snapshot_rules.is_dir():
                    raise RulesDirError(
                        f"rules directory {rules_rel.as_posix()} is not in the {snapshot.mode} snapshot; "
                        "commit or stage it (untracked and ignored files are not part of a snapshot)",
                        target_files=["--rules-dir"],
                        fix=f"git add {rules_rel.as_posix()}",
                    )
            return _run(
                workspace,
                targets=snapshot_targets(snapshot, workspace),
                expand=False,
                phase=phase,
                fix=False,
                dry_run=False,
                rules_dir=snapshot_rules,
                source_root=snapshot.root,
                facts_enabled=facts_enabled,
                snapshot=snapshot,
            )


run_project_rules = RunProjectRulesUseCase().execute


def snapshot_targets(snapshot: Snapshot, workspace: Path, *, git_filter: bool = False) -> list[str]:
    """The snapshot's changed files, then every Markdown file whose relative links point at a deleted path.

    ``workspace`` is the materialized snapshot, or the working tree when the
    snapshot is evaluated in place (``git_filter`` then skips Git-ignored files).
    Deleting a document breaks the links to it in files the commit does not
    touch, so those files are checked too.
    """
    targets = list(snapshot.changed)
    if not snapshot.deleted:
        return targets
    deleted = set(snapshot.deleted)
    for name in snapshot.deleted:  # links to a directory that lost files
        deleted.update(parent.as_posix() for parent in PurePosixPath(name).parents if parent.as_posix() != ".")
    cache = WorkspaceCache(workspace, git_filter=git_filter)
    for path in cache.find_files(workspace, extensions=(".md",)):
        rel = path.relative_to(workspace).as_posix()
        if rel in targets:
            continue
        for link in cache.get_links(path):
            target = local_target(link.target)
            if target is None:
                continue
            resolved = Path(os.path.normpath(path.parent / target.path))
            if resolved.is_relative_to(workspace) and resolved.relative_to(workspace).as_posix() in deleted:
                targets.append(rel)
                break
    return targets


def _snapshot_rules_dir(snapshot: Snapshot, rules_dir: Path | None) -> Path | None:
    """``rules_dir`` relative to the repository, so it is read from the snapshot, not the working tree."""
    if rules_dir is None:
        return None
    resolved = rules_dir.resolve()
    if not resolved.is_relative_to(snapshot.root):
        raise RulesDirError(
            f"rules directory {resolved} is outside the repository {snapshot.root}; a snapshot run reads rules "
            "from the snapshot only, so keep custom rules in the repository",
            target_files=["--rules-dir"],
            fix="Move the custom rules into the repository and pass that directory to --rules-dir",
        )
    return resolved.relative_to(snapshot.root)
