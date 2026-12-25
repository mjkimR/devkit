"""``devkit.post_finish`` extension: the spec cleanup after ``devkit worktree finish`` or ``devkit_agt.features.integration``.

devkit calls ``after_finish(base, result)`` in the base checkout once the task's branch is merged and its worktree
removed, or once ``finish --discard`` dropped it unmerged (``discarded``) at a close. When the approval-bound local
integration service (``devkit_agt.features.integration``) prepares and executes a request, it calls ``integration_plan``,
``integration_validate`` and ``integration_run`` on the same extension object so the cleanup scope is bound to the
approved request digest and never sweeps records outside the finished worktree or at an unapproved revision.

The result names the activity branch (``branch``: ``plan-<slug>`` or ``dev-<slug>``) and its ``slug`` without the
prefix, which names the proposal. A project that deploys the ``development`` bundle then needs two cleanups the merge cannot
do:

- ``docs/work/proposals/PROP-<slug>/``: a handoff deleted the proposal in the worktree; the merge removed its tracked
  files here but leaves the empty directories (``PruneProposalsUseCase``);
- the task's work scope record: its worktree is gone, so the record is stale (``CAP-COLL-work-scope-registry``).
  Only the records of the finished worktree are removed, at the revision read here, as ``scope sweep --apply``
  would remove them; other stale records stay for an explicit sweep. A ``--no-worktree`` task ran in the base
  checkout itself (the result's ``path``), which is still there, so a sweep would keep its record: the base
  checkout's own record is released instead, as ``scope release`` would.

Each cleanup returns one notice line per change, and neither failure stops the other: a prune that fails (a
directory that cannot be listed or removed) is a ``SPEC_PROPOSAL_CLEANUP_FAILED`` warning whose fix is
``devkit spec proposal prune <slug>``, and the sweep still runs; when the record removal fails (a malformed
``[tool.spec]``, a registry timeout), its error is returned next to the prune notices, which devkit reports as a
warning (``SPEC_CONFIG_INVALID``, ``SPEC_SCOPE_TIMEOUT``, ...), and its fix ends with
``devkit spec scope sweep --apply``. A project without the ``development`` bundle is left alone.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path, PurePosixPath
from typing import Any

from devkit.advisory import AdvisoryError
from devkit_agt.features.integration import (
    CleanupContractError,
    CleanupResult,
    CleanupTarget,
    IntegrationContext,
    StaleRequestError,
)
from devkit_agt.features.worktree import FinishResult, slug_of
from devkit_core.base.errors import GitError
from devkit_core.core.git import run_git
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT
from devkit_docs.base.layout import unnamespaced
from devkit_docs.features.documents.services.workspace import classify_workspace

from devkit_spec.base.axes import is_sdd_owned
from devkit_spec.base.errors import PostFinishCleanupNotice, ProposalCleanupWarning, SpecError
from devkit_spec.base.units import PROPOSAL_ROOTS, is_spec_dir
from devkit_spec.features.proposals.usecases.prune import PruneProposalsUseCase
from devkit_spec.features.proposals.usecases.scaffold import require_slug
from devkit_spec.features.scope.models.model import Verdict
from devkit_spec.features.scope.repositories.location import load_token
from devkit_spec.features.scope.usecases.flow import ReleaseScopeUseCase, Session, open_session, own

KIND_PROPOSAL = "proposal-prune"
KIND_SCOPE = "scope-record"
_SWEEP_FIX = f"run {DEVKIT} spec scope sweep --apply to remove the finished worktree's scope record"


def _cleanup_enabled(base: Path, slug: str, tip: str | None = None) -> bool:
    """Check only the finished slug, on the pinned source for approval-bound cleanup."""
    from devkit_agt.features.rules import committed_anchors
    from devkit_dist.features.project import read_development_approach

    installed = (base / ".devkit" / "managed" / "development").is_dir()
    if not installed and read_development_approach(base).approach != "adaptive-dev":
        return False
    slug = _prune_slug(slug)
    if not slug:
        return installed
    proposals = [f"{prefix}/PROP-{slug}/proposal.md" for prefix in PROPOSAL_ROOTS]
    if tip is None:
        paths = [p.relative_to(base).as_posix() for p in base.glob(f"specs/*/*-{slug}/spec.md")]
        for proposal in proposals:
            if (base / proposal).exists():
                paths.append(proposal)
            paths.extend(p.relative_to(base).as_posix() for p in base.glob(f"docs/packages/*/{proposal[5:]}"))
    else:
        bundles = [f"{prefix}/PROP-{slug}" for prefix in PROPOSAL_ROOTS]
        raw = run_git(base, "ls-tree", "-rz", "--name-only", tip, "--", "specs", *bundles, "docs/packages")
        paths = raw.decode("utf-8", errors="surrogateescape").split("\0")
    anchors = [
        path
        for path in paths
        if unnamespaced(path) in proposals
        or (path.endswith("/spec.md") and path.count("/") == 3 and is_spec_dir(PurePosixPath(path).parent.name, slug))
    ]
    for path in anchors:
        text = run_git(base, "show", f"{tip}:{path}").decode() if tip else None
        if classify_workspace(base, path, text=text, files=paths if tip else None).kind != "formal":
            return False
    if installed:
        return True
    bindings = committed_anchors(base, tip or "HEAD")
    return any(path in bindings and is_sdd_owned(bindings[path]) for path in anchors)


def _scoped_cleanup_enabled(context: IntegrationContext) -> bool:
    plan = context.finish
    return _cleanup_enabled(Path(plan.base), slug_of(plan.branch), plan.source_sha)


def _prune_slug(slug: str) -> str:
    try:
        return require_slug(slug)
    except SpecError:
        return ""


def _prune_step(
    base: Path, slug: str, approved: tuple[str, ...] | None = None
) -> tuple[bool, list[str | AdvisoryError]]:
    lines: list[str | AdvisoryError] = []
    try:
        pruned = PruneProposalsUseCase().execute(base, slug, approved=approved)
    except SpecError:  # a slug that cannot name a proposal has none to prune
        pruned = []
    except OSError as exc:  # a directory that cannot be listed or removed: report it and still sweep
        target = next(
            (f"{p}/PROP-{slug}" for p in PROPOSAL_ROOTS if (base / p / f"PROP-{slug}").is_dir()),
            f"{PROPOSAL_ROOTS[-1]}/PROP-{slug}",
        )
        lines.append(
            ProposalCleanupWarning(
                f"the empty proposal directories of {target} could not be pruned: {exc}",
                target_files=[target],
                fix=f"Fix the permissions of the directory in [TARGET], then run {DEVKIT} spec proposal prune {slug}",
            )
        )
        return False, lines
    lines.extend(f"removed empty proposal directory {path}" for path in pruned)
    return True, lines


def _with_sweep_fix(exc: AdvisoryError) -> AdvisoryError:
    exc.fix = f"{exc.fix.rstrip('.')}, then {_SWEEP_FIX}" if exc.fix else _SWEEP_FIX.capitalize()
    return exc


def _worktree_records(session: Session, base: Path, worktree: Path) -> dict[str, int]:
    if worktree.resolve() == base.resolve():
        if load_token(session.location.token_path) is None:
            return {}
        mine = own(session)
        return {} if mine is None else {mine.record.task_id: mine.record.revision}
    records, _ = session.registry.query(session.location.namespace, session.deadline)
    finished = worktree.resolve()
    return {record.task_id: record.revision for record in records if Path(record.worktree).resolve() == finished}


def _sweep(base: Path, worktree: Path) -> list[str | AdvisoryError]:
    session = open_session(base)
    if worktree.resolve() == base.resolve():  # a --no-worktree task: the base checkout's own record
        released = ReleaseScopeUseCase().execute(session)
        done = [f"released the scope record of {released.task}"] if released.task and not released.already else []
        return [*done, *released.notices]
    expected = _worktree_records(session, base, worktree)
    if not expected:
        return []
    namespace = session.location.namespace
    results = session.registry.sweep(namespace, True, expected, session.deadline, only=set(expected))
    removed = [result.task_id for result in results if result.verdict is Verdict.REMOVED]
    return [f"removed the scope record of {task}" for task in removed]


def _scope_mode(base: Path, worktree: Path) -> str:
    return "base" if worktree.resolve() == base.resolve() else "worktree"


def _proposal_targets(context: IntegrationContext) -> tuple[CleanupTarget, ...]:
    """Use pinned Git history so handoff deletion and successful prune cannot change retry scope."""
    plan = context.finish
    slug = _prune_slug(slug_of(plan.branch))
    if not slug:
        return ()
    targets = []
    for prefix in PROPOSAL_ROOTS:
        identity = f"{prefix}/PROP-{slug}"
        history = run_git(
            Path(plan.base),
            "log",
            "-1",
            "--full-history",
            "--format=%H",
            plan.source_sha,
            plan.target_sha,
            "--",
            identity,
        )
        if history.strip():
            targets.append(CleanupTarget(KIND_PROPOSAL, identity, plan.source_sha))
    return tuple(targets)


def _parse_targets(
    context: IntegrationContext, targets: tuple[CleanupTarget, ...]
) -> tuple[tuple[CleanupTarget, ...], dict[str, tuple[str, str, int]]]:
    expected_prune = _proposal_targets(context)
    prune_targets: list[CleanupTarget] = []
    scope_targets: dict[str, tuple[str, str, int]] = {}
    for target in targets:
        if target.kind == KIND_PROPOSAL:
            prune_targets.append(target)
        elif target.kind == KIND_SCOPE:
            parts = target.revision.split(":", 2)
            if (
                target.identity in scope_targets
                or len(parts) != 3
                or parts[0] not in {"worktree", "base"}
                or not parts[1]
                or not parts[2].isdigit()
                or int(parts[2]) < 1
            ):
                raise CleanupContractError(
                    "scope-record cleanup target requires a unique task id and '<mode>:<namespace>:<revision>' revision"
                )
            scope_targets[target.identity] = (parts[0], parts[1], int(parts[2]))
        else:
            raise CleanupContractError(f"unknown spec cleanup target kind: {target.kind}")
    if tuple(prune_targets) != expected_prune:
        raise StaleRequestError("approved proposal cleanup target does not match the branch and source commit")
    return tuple(prune_targets), scope_targets


def _is_post_git(base: Path, context: IntegrationContext) -> bool:
    """Whether the Git part is done: the base HEAD contains the result (the source under ``ff-only`` or for a
    cleanup-only request; later commits on the base are allowed) and the worktree is gone."""
    plan = context.finish
    try:
        run_git(base, "merge-base", "--is-ancestor", context.result_sha or plan.source_sha, "HEAD")
    except GitError:
        return False
    return plan.worktree_identity is None or not Path(plan.path).exists()


def _verify_scope_targets(
    session: Session,
    base: Path,
    worktree: Path,
    expected: Mapping[str, tuple[str, str, int]],
) -> dict[str, int]:
    mode = _scope_mode(base, worktree)
    namespace = session.location.namespace
    for exp_mode, exp_ns, _ in expected.values():
        if exp_mode != mode or exp_ns != namespace:
            raise StaleRequestError("the finished worktree's scope namespace or mode changed since preparation")
    current = _worktree_records(session, base, worktree)
    if any(task_id not in expected or expected[task_id][2] != rev for task_id, rev in current.items()):
        raise StaleRequestError("the finished worktree's scope record changed since the request was prepared")
    return current


def _run_scoped_sweep(
    base: Path, worktree: Path, expected: Mapping[str, tuple[str, str, int]]
) -> tuple[bool, list[str | AdvisoryError]]:
    session = open_session(base)
    current = _verify_scope_targets(session, base, worktree, expected)
    if not expected or not current:
        return True, []
    if worktree.resolve() == base.resolve():
        task_id = next(iter(current))
        released = ReleaseScopeUseCase().execute(session, task_id=task_id)
        done = [f"released the scope record of {released.task}"] if released.task and not released.already else []
        return True, [*done, *released.notices]
    namespace = session.location.namespace
    remaining = {task_id: expected[task_id][2] for task_id in current}
    results = session.registry.sweep(namespace, True, remaining, session.deadline, only=set(remaining))
    if any(result.reason == "stale-revision" for result in results):
        raise StaleRequestError("the finished worktree's scope record changed since the request was prepared")
    removed = [result.task_id for result in results if result.verdict is Verdict.REMOVED]
    all_removed = len(removed) == len(remaining) and all(result.verdict is Verdict.REMOVED for result in results)
    return all_removed, [f"removed the scope record of {task}" for task in removed]


class _Cleanup:
    """Dual-mode ``devkit.post_finish`` extension: classic callable and ``ScopedCleanup``."""

    integration_local_only = True

    def __call__(self, base: Path, result: dict[str, Any]) -> list[str | AdvisoryError] | None:
        """Prune the slug's empty proposal directories and remove the finished worktree's scope records."""
        slug = str(result.get("slug", ""))
        if not _cleanup_enabled(base, slug):
            return None
        _, lines = _prune_step(base, slug)
        try:
            lines += _sweep(base, Path(str(result.get("path", ""))))
        except AdvisoryError as exc:  # keep the prune notices; the record waits for an explicit sweep
            lines.append(_with_sweep_fix(exc))
        return lines or None

    def integration_plan(self, context: IntegrationContext) -> tuple[CleanupTarget, ...]:
        """Declare the exact proposal directory and scope-record targets for ``context``."""
        base = Path(context.finish.base)
        if not _scoped_cleanup_enabled(context):
            return ()
        targets = list(_proposal_targets(context))
        worktree = Path(context.finish.path)
        session = open_session(base)
        mode = _scope_mode(base, worktree)
        namespace = session.location.namespace
        records = _worktree_records(session, base, worktree)
        for task_id, revision in sorted(records.items()):
            targets.append(CleanupTarget(KIND_SCOPE, task_id, f"{mode}:{namespace}:{revision}"))
        return tuple(targets)

    def integration_validate(self, context: IntegrationContext, targets: tuple[CleanupTarget, ...]) -> None:
        """Verify that ``targets`` still match the branch and the finished worktree's scope records."""
        base = Path(context.finish.base)
        if not _scoped_cleanup_enabled(context):
            if targets:
                raise StaleRequestError("the finished work is no longer eligible for SDD cleanup")
            return
        _, expected_scope = _parse_targets(context, targets)
        post_git = _is_post_git(base, context)
        worktree = Path(context.finish.path)
        try:
            session = open_session(base)
            current = _verify_scope_targets(session, base, worktree, expected_scope)
        except StaleRequestError:
            raise
        except AdvisoryError:
            if post_git:
                return  # defer transient post-git registry errors to integration_run so proposal pruning still runs
            raise
        if not post_git and len(current) != len(expected_scope):
            raise StaleRequestError("the approved scope record is missing; prepare a new request")

    def integration_run(
        self, context: IntegrationContext, result: FinishResult, targets: tuple[CleanupTarget, ...]
    ) -> CleanupResult:
        """Execute the approved proposal prune and scope-record cleanup targets."""
        del result
        base = Path(context.finish.base)
        if not _scoped_cleanup_enabled(context):
            if targets:
                raise StaleRequestError("the finished work is no longer eligible for SDD cleanup")
            return CleanupResult(done=True)
        prune_targets, expected_scope = _parse_targets(context, targets)
        done = True
        items: list[str | AdvisoryError] = []
        if prune_targets:
            prune_ok, prune_items = _prune_step(
                base, slug_of(context.finish.branch), tuple(target.identity for target in prune_targets)
            )
            done = done and prune_ok
            items.extend(prune_items)
        try:
            sweep_ok, sweep_items = _run_scoped_sweep(base, Path(context.finish.path), expected_scope)
            done = done and sweep_ok
            items.extend(sweep_items)
        except StaleRequestError:
            raise
        except AdvisoryError as exc:
            done = False
            items.append(_with_sweep_fix(exc))
        notices = tuple(item if isinstance(item, AdvisoryError) else PostFinishCleanupNotice(item) for item in items)
        return CleanupResult(done=done, notices=notices)


after_finish = _Cleanup()
integration_local_only = after_finish.integration_local_only
integration_plan = after_finish.integration_plan
integration_validate = after_finish.integration_validate
integration_run = after_finish.integration_run
