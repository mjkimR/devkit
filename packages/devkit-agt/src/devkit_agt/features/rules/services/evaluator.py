"""One evaluation of a rule set: policy validation, phase filtering, target scoping, checks, autofix and the
convergence recheck."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace

from devkit.advisory import AdvisoryError, Level
from devkit_core.core.logs import get_logger
from devkit_dist.features.project.repositories.receipt import CONFIG_PATH, RECEIPT_PATH

from devkit_agt.features.rules.models.contracts import (
    Autofixable,
    Phase,
    Rule,
    RuleContext,
    RuleOmission,
    Severity,
    Violation,
    rule_file,
)
from devkit_agt.features.rules.models.errors import (
    ChangeEvidenceNotice,
    RuleExecutionError,
    RuleProblem,
    SettingsError,
)
from devkit_agt.features.rules.models.phases import effective_phase, runs_in_phase
from devkit_agt.features.rules.models.policy import effective_severity, validate_policy
from devkit_agt.features.rules.models.settings import match_path
from devkit_agt.features.rules.services.changes import refresh_context_changes

logger = get_logger(__name__)

_OMISSION_CODE = re.compile(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*")


@dataclass
class EvaluationResult:
    violations: list[Violation] = field(default_factory=list)
    errors: list[RuleProblem] = field(default_factory=list)
    # IDs of the active rules the final check pass did not evaluate, because no explicit target matched their
    # declared ``inputs`` (``scope_rules``).
    skipped: list[str] = field(default_factory=list)
    omissions: list[RuleOmission] = field(default_factory=list)

    @property
    def blocking_violations(self) -> list[Violation]:
        """Unfixed error-severity violations: the findings that fail a run."""
        return [v for v in self.violations if v.severity is Severity.ERROR and not v.fixed]

    @property
    def ok(self) -> bool:
        """Whether the evaluation completed without problems and no blocking violation remains."""
        return not self.errors and not self.blocking_violations


def _finding_key(v: Violation) -> tuple[str, str, str]:
    """Identity of a finding across the fix pass; the line is left out because fixes may move it."""
    return v.rule_id, v.file, v.message


def scope_rules(ctx: RuleContext, rules: Sequence[Rule], modified: Iterable[str] = ()) -> tuple[list[Rule], list[str]]:
    """The rules of ``rules`` a run must evaluate, and the IDs of those it can skip.

    A rule with declared ``inputs`` (read with ``getattr``) is skipped in a run with explicit targets
    (``ctx.has_targets`` in a working-tree run, or a snapshot run with changed or deleted paths) when no candidate
    path, before ``[rules] exclude``, and no file in ``modified`` (the files fixes wrote) matches one of its patterns.
    Candidate paths are ``ctx.targets``, plus ``ctx.snapshot.deleted`` for a Git snapshot run. A candidate that is
    the project configuration ``.devkit/config.toml`` or the installation receipt ``.devkit/installation.json`` keeps
    every rule, since rule policy and rule definitions can change any rule's findings. Undeclared rules always run,
    and so does every rule of a whole-workspace run without explicit targets or snapshot changes.
    """
    if ctx.snapshot is None:
        if not ctx.has_targets:
            return list(rules), []
        names = list(ctx.targets)
    else:
        names = list(ctx.targets)
        names.extend(ctx.snapshot.deleted)
        if not names:
            return list(rules), []
    names.extend(relative for path in modified if (relative := ctx.relative_path(path)) is not None)
    if CONFIG_PATH in names or RECEIPT_PATH in names:
        return list(rules), []
    selected: list[Rule] = []
    skipped: list[str] = []
    for rule in rules:
        inputs: tuple[str, ...] | None = getattr(rule, "inputs", None)
        candidates = [*names, *ctx.changes] if getattr(rule, "change_scope", False) else names
        if inputs is None or any(match_path(pattern, name) for pattern in inputs for name in candidates):
            selected.append(rule)
        else:
            skipped.append(rule.id)
    return selected, skipped


def evaluate_rules(ctx: RuleContext, rules: Sequence[Rule]) -> EvaluationResult:
    """Evaluate ``rules`` in order against ``ctx``, applying autofix and one convergence recheck when asked.

    The project policy in ``ctx`` is validated first, together with every
    rule's ``inputs`` declaration; any problem is returned without running a
    rule. Only rules active in ``ctx.phase`` (after phase overrides) run, minus
    those ``scope_rules`` skips for the explicit targets; their IDs are returned
    in ``skipped``. With ``ctx.fix`` (and not ``ctx.dry_run``) every selected
    autofixable rule fixes, then the rules ``scope_rules`` selects for the
    targets plus the modified files check again (every active rule when a fix
    failed, since its writes are unknown): a fixable initial finding of a rule
    the recheck ran that it no longer reports is returned with ``fixed`` set,
    every initial finding of a rule the recheck did not run (it omitted
    itself) is returned as found, followed by the recheck's findings.
    """
    resolvers, policy_errors = validate_policy(
        rules,
        phase_overrides=ctx.phase_overrides,
        severity_overrides=ctx.severity_overrides,
        settings=ctx.rule_settings,
    )
    if policy_errors:
        return EvaluationResult(errors=list(policy_errors))
    ctx.settings_resolvers = resolvers
    # Content bundles know which sources retain historical paths. Keep their grammar out of the engine.
    ctx.markdown_relocations = tuple(
        resolve for rule in rules if callable(resolve := getattr(rule, "relocated_markdown_target", None))
    )

    active = [
        r
        for r in rules
        if runs_in_phase(effective_phase(r, ctx.phase_overrides), ctx.phase)
        and not (ctx.phase == Phase.HYGIENE and getattr(r, "change_scope", False))
    ]
    selected, skipped = scope_rules(ctx, active)
    result = EvaluationResult(skipped=skipped)
    _log_skipped(skipped)
    selected = _applicable(ctx, selected, result)
    initial = _check_rules(ctx, selected, "execution", result.errors)
    if not ctx.fix or ctx.dry_run or result.errors:
        result.violations = initial
        return result

    modified = _apply_fixes(ctx, selected, result.errors)
    if not modified and not result.errors:
        result.violations = initial
        return result

    if result.errors:
        rechecked, skipped = active, []
    else:
        rechecked, skipped = scope_rules(ctx, active, modified)
    result.skipped = skipped
    result.omissions = []
    if any(getattr(r, "change_scope", False) for r in active):
        refresh_context_changes(ctx, modified=modified, all_changes=bool(result.errors))
    rechecked = _applicable(ctx, rechecked, result)
    recheck = _check_rules(ctx, rechecked, "recheck", result.errors)
    ran = {rule.id for rule in rechecked}
    result.violations = recheck if result.errors else _mark_fixed(initial, recheck, ran)
    return result


def _applicable(ctx: RuleContext, rules: Sequence[Rule], result: EvaluationResult) -> list[Rule]:
    applicable = []
    for rule in rules:
        try:
            if getattr(rule, "change_scope", False) and (
                not ctx.change_available or any(not c.available for c in ctx.changes.values())
            ):
                result.omissions.append(
                    RuleOmission(
                        rule.id,
                        ChangeEvidenceNotice.code,
                        "exact textual change evidence is unavailable for one or more selected paths",
                    )
                )
            omit = getattr(rule, "omission", lambda _ctx: None)(ctx)
            if omit is not None:
                if not isinstance(omit, RuleOmission):
                    raise TypeError("omission must return RuleOmission or None")
                if not isinstance(omit.code, str) or _OMISSION_CODE.fullmatch(omit.code) is None:
                    raise ValueError(f"omission code must be UPPER_SNAKE, got {omit.code!r}")
                result.omissions.append(omit)
            else:
                if not getattr(rule, "change_scope", False) or ctx.change_available:
                    applicable.append(rule)
        except Exception as exc:
            result.errors.append(_execution_error(rule, f"{rule.id}: applicability failed", exc))
    return applicable


def _log_skipped(skipped: Sequence[str]) -> None:
    if skipped:
        logger.info("Skipped rules no explicit target can affect (declared inputs): %s", ", ".join(skipped))


def _check_rules(ctx: RuleContext, rules: Sequence[Rule], stage: str, errors: list[RuleProblem]) -> list[Violation]:
    """Every rule's findings, with the effective phase and severity; a rule that raises adds to ``errors``."""
    violations: list[Violation] = []
    for rule in rules:
        try:
            found = rule.check(ctx)
        except SettingsError as exc:
            errors.append(
                SettingsError(
                    f"Invalid settings ({rule.id}): {exc}",
                    rule_id=rule.id,
                    input_error=exc.input_error,
                    target_files=exc.target_files,
                )
            )
            continue
        except Exception as exc:
            errors.append(_execution_error(rule, f"Rule {stage} error ({rule.id}): {exc}", exc))
            continue
        phase = effective_phase(rule, ctx.phase_overrides)
        severity = effective_severity(rule, ctx.severity_overrides)
        valid: list[Violation] = []
        for v in found:
            v.phase = phase
            v.severity = severity
            try:
                if severity is Severity.NOTICE and (v.remediation or v.fixable or v.fixed):
                    raise ValueError("NOTICE findings cannot request or claim repair")
                if getattr(rule, "change_scope", False):
                    span = v.change_span
                    change = ctx.changes.get(v.file)
                    if span is None or change is None:
                        raise ValueError("change-scoped finding needs selected source evidence")
                    if not change.available:
                        continue
                    if not change.affects(span):
                        raise ValueError("finding construct must overlap its exact source change")
                valid.append(v)
            except ValueError as exc:
                errors.append(_execution_error(rule, f"Invalid finding ({rule.id}): {exc}", exc))
        violations.extend(valid)
    return violations


def _apply_fixes(ctx: RuleContext, rules: Sequence[Rule], errors: list[RuleProblem]) -> set[str]:
    """Run every autofixable rule's ``fix`` and return the modified files.

    Returned paths are invalidated in the cache after each fix, so the next
    fixer reads fresh contents. A fixer that raises adds to ``errors``, clears
    the whole cache (its partial writes are unknown) and stops the pass.
    """
    modified: set[str] = set()
    for rule in rules:
        if effective_severity(rule, ctx.severity_overrides) is Severity.NOTICE or not isinstance(rule, Autofixable):
            continue
        try:
            changed = rule.fix(ctx)
        except Exception as exc:
            errors.append(_execution_error(rule, f"Rule fix error ({rule.id}): {exc}", exc))
            ctx.cache.invalidate_all()
            break
        if changed:
            modified.update(changed)
            ctx.cache.invalidate_many(changed)
    return modified


def _mark_fixed(initial: Sequence[Violation], recheck: Sequence[Violation], ran: Iterable[str]) -> list[Violation]:
    """Fixed copies of the initial fixable findings the recheck no longer reports, then the recheck's findings.

    A finding counts as fixed when the recheck reports fewer findings with its
    identity (rule, file, message) than the initial check did; the line is not
    compared, because a fix may move it. Only a rule in ``ran`` (the IDs of the
    rules the recheck ran) can vouch for a repair: every finding of a rule the
    recheck did not run, fixable or not, is returned as found. The inputs are
    not modified.
    """
    remaining = Counter(_finding_key(v) for v in recheck)
    checked = set(ran)
    reported: list[Violation] = []
    for v in initial:
        # First: the recheck cannot report again the findings of a rule it did not run, manual ones included.
        if v.rule_id not in checked:
            reported.append(v)
            continue
        if not v.fixable:
            continue
        key = _finding_key(v)
        if remaining[key] > 0:
            remaining[key] -= 1
            continue
        reported.append(replace(v, fixed=True))
    return [*reported, *recheck]


def _execution_error(rule: Rule, message: str, exc: Exception) -> RuleExecutionError:
    """A rule that raised, attributed to the rule.

    An ``ERROR`` advisory the rule raised (a pinned write, a malformed configuration the rule reads) keeps its own
    code, mode, fix and targets, so the caller can act on it. Anything else is logged with its traceback and reported
    with the file defining the rule.
    """
    if isinstance(exc, AdvisoryError) and exc.level is Level.ERROR:
        logger.info(message)
        return RuleExecutionError(
            message,
            *exc.details,
            rule_id=rule.id,
            code=exc.code,
            actor=exc.actor,
            retry=exc.retry,
            guardrail=exc.guardrail,
            input_error=exc.input_error,
            retry_after=exc.retry_after,
            fix=exc.fix,
            what_to_report=exc.what_to_report,
            target_files=exc.target_files,
            exit_code=exc.exit_code,
        )
    logger.exception(message)
    source = rule_file(rule)
    return RuleExecutionError(message, rule_id=rule.id, target_files=[str(source)] if source else [])
