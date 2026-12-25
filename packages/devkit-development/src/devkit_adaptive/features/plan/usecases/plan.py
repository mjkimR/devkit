"""Resolve the plan of one verification tier (CAP-DLV-adaptive-kernel ``resolved-plan``, ``check-inputs``,
``project-check-warning`` and ``uncovered-paths``)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError, Level
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.invocation import devkit_command
from devkit_docs.features.documents.usecases.owners import EntrypointOwnersUseCase
from devkit_docs.utils.paths import normalize

from devkit_adaptive.base.errors import BoundaryViolation, ProjectCheckMissing
from devkit_adaptive.features.boundary.usecases.changes import TaskChangesUseCase
from devkit_adaptive.features.extensions.repositories.worktree import repository as work_tree
from devkit_adaptive.features.extensions.usecases.resolve import ResolveExtensionsUseCase
from devkit_adaptive.features.plan.models.plan import (
    BASE,
    BASE_VARIABLE,
    BATCH_TIER,
    CHANGED_VARIABLE,
    PATHS,
    TASK,
    Owner,
    Plan,
    PlanRequest,
)
from devkit_adaptive.features.plan.repositories import git
from devkit_adaptive.features.plan.repositories.documents import deleted_documents, indexed_documents, literal_paths
from devkit_adaptive.features.plan.services.selection import (
    document_targets,
    parse_tier,
    project_check_missing,
    require_gate,
    select_checks,
    select_roles,
)
from devkit_adaptive.utils.git import revision

INPUT_FIX = "Pass exactly one of --paths <path>... (repeatable), --base <rev> or --task <id>"
PATHS_FIX = "Pass literal workspace-relative paths: no glob, no leading /, no .. segment"


@dataclass(frozen=True)
class DocumentFacts:
    """``owners`` maps each changed path some current document covers to those documents; ``indexed`` holds the
    changed paths that are indexed documents; ``notices`` the index problems devkit-docs reported."""

    owners: dict[str, tuple[Owner, ...]] = field(default_factory=dict)
    indexed: frozenset[str] = frozenset()
    notices: tuple[AdvisoryError, ...] = ()


def document_facts(root: Path, changed: Sequence[str]) -> DocumentFacts:
    """The entrypoint owners of ``changed`` (``EntrypointOwnersUseCase``, the selection of ``devkit docs list
    --file``: current, non-historical documents of the selected namespaces) and which of them are indexed documents.
    A path that is no literal workspace-relative path has no owner; neither has a deleted document, which counts as
    an indexed document."""
    literal = literal_paths(changed)
    if not literal:
        return DocumentFacts()
    result = EntrypointOwnersUseCase().execute(root, literal)
    deleted = deleted_documents(root, literal)
    owners = {
        path: tuple(Owner(document.id, document.path) for document in documents)
        for path, documents in result.owners.items()
        if documents and path not in deleted
    }
    return DocumentFacts(owners, indexed_documents(root, literal), tuple(result.notices))


def input_mode(request: PlanRequest) -> str:
    """The one input mode of ``request``; ``ArgumentError`` when none or more than one is given."""
    given = [
        mode
        for mode, present in (
            (PATHS, bool(request.paths)),
            (BASE, request.base is not None),
            (TASK, request.task is not None),
        )
        if present
    ]
    if len(given) != 1:
        found = ", ".join(f"--{mode}" for mode in given) or "none"
        raise ArgumentError(
            f"plan takes exactly one input of --paths, --base and --task (given: {found})",
            target_files=["--paths", "--base", "--task"],
            fix=INPUT_FIX,
        )
    return given[0]


def given_paths(values: tuple[str, ...]) -> tuple[str, ...]:
    """``--paths`` values normalized, sorted and unique; ``ArgumentError`` for a path that is not literal and
    workspace-relative."""
    result: set[str] = set()
    for value in values:
        try:
            result.add(normalize(value))
        except AdvisoryError as exc:
            raise ArgumentError(f"--paths {value!r}: {exc.message}", target_files=["--paths"], fix=PATHS_FIX) from exc
    return tuple(sorted(result))


def head_not_descendant(task: str, recorded: str, head: str) -> BoundaryViolation:
    """The ``ADAPTIVE_BOUNDARY_VIOLATION`` warning of a task plan whose worktree HEAD does not descend from the
    recorded HEAD: its committed paths are unknown, so the plan lists only the worktree changes."""
    return BoundaryViolation(
        f"task {task}: HEAD {head} does not descend from the recorded HEAD {recorded}; the plan does not include "
        "the task's committed paths",
        level=Level.WARNING,
        fix=f"Run {devkit_command(f'adaptive boundary audit --task {task}')} and resolve its findings before trusting "
        "the plan",
    )


class PlanUseCase(BaseUseCase):
    """``execute(root, request) -> Plan``.

    ``root`` is the workspace root; it may be ``None`` only with ``--bundle`` and ``--paths``, where nothing of a
    project is read: the extension comes from the bundle source alone and no document index is read, so a batch plan
    lists no owners and reports every changed path no ``docs.ignore`` prefix covers as uncovered.

    - ``--paths``: the given paths are the changes; no Git is read, no file written, no environment set.
    - ``--base <rev>``: the committed paths of ``rev..HEAD`` plus the uncommitted and untracked paths of the worktree
      at ``root``; writes ``<git-common-dir>/devkit-adaptive/plan/batch-<base commit>.changed``.
    - ``--task <id>``: the recorded HEAD and changed paths of ``TaskChangesUseCase``; writes ``<id>.changed``; each
      other unparseable boundary record becomes an ``ADAPTIVE_BOUNDARY_RECORD_INVALID`` notice, and a worktree HEAD
      that does not descend from the recorded HEAD an ``ADAPTIVE_BOUNDARY_VIOLATION`` warning (the committed paths
      are then left out).

    Outside ``--paths`` every listed check carries ``DEVKIT_ADAPTIVE_BASE`` (full base commit ID) and
    ``DEVKIT_ADAPTIVE_CHANGED`` (the absolute changed-path file). A ``batch`` plan adds the document targets and the
    ``ADAPTIVE_PROJECT_CHECK_MISSING`` notice when no batch check comes from the project configuration. No tracked
    file, index or approach value is read or written beyond that.

    Raises ``ArgumentError`` for a bad tier, input or path and an undeclared gate, ``ExtensionsRefused`` for invalid
    extensions, ``ADAPTIVE_REPOSITORY_UNSUPPORTED`` and ``ADAPTIVE_REVISION_UNRESOLVED`` for ``--base``, and the
    ``TaskChangesUseCase`` errors for ``--task``.
    """

    def execute(self, root: Path | None, request: PlanRequest) -> Plan:
        tier = parse_tier(request.tier)
        mode = input_mode(request)
        if root is None and (request.bundle is None or mode != PATHS):
            raise ValueError("a workspace root is required unless --bundle is read with --paths")
        paths = given_paths(request.paths) if mode == PATHS else ()
        extensions = ResolveExtensionsUseCase().execute(root, request.bundle)
        require_gate(extensions, tier)

        notices: list[AdvisoryError] = []
        task = base = head = changed_file = None
        env: dict[str, str] = {}
        if mode == PATHS:
            changed = paths
        else:
            assert root is not None
            if mode == TASK:
                assert request.task is not None
                changes = TaskChangesUseCase().execute(root, request.task)
                notices.extend(changes.notices)
                if not changes.descendant:
                    notices.append(head_not_descendant(request.task, changes.record.head, changes.head))
                task, base, head, changed = request.task, changes.record.head, changes.head, changes.changed
                key = request.task
                repository = work_tree(root)
            else:
                assert request.base is not None
                repository = work_tree(root)
                base, head = revision(repository, request.base), revision(repository, "HEAD")
                changed = tuple(git.changes(repository, base, head))
                key = f"batch-{base}"
            changed_file = str(git.write_changed(repository, key, changed))
            env = {BASE_VARIABLE: base, CHANGED_VARIABLE: changed_file}

        checks = select_checks(extensions, tier, changed, env)
        roles = select_roles(extensions, tier)
        documents = uncovered = None
        if tier == BATCH_TIER:
            facts = document_facts(root, changed) if root is not None else DocumentFacts()
            notices.extend(facts.notices)
            documents, uncovered = document_targets(changed, facts.owners, extensions.docs_ignore, facts.indexed)
            if project_check_missing(extensions):
                notices.append(
                    ProjectCheckMissing(
                        "no batch check comes from the project configuration: the batch tier names no complete "
                        "project verification",
                        target_files=[".devkit/config.toml"],
                    )
                )
        return Plan(
            tier=tier,
            mode=mode,
            changed=tuple(changed),
            checks=checks,
            roles=roles,
            task=task,
            base=base,
            head=head,
            changed_file=changed_file,
            documents=documents,
            uncovered=uncovered,
            document_index=tier == BATCH_TIER and root is not None,
            notices=tuple(notices),
        )
