"""Spec bundles: the ``spec.md``, ``plan.md`` and ``tasks.md`` skeletons a handoff or ``devkit spec new`` writes.

A spec bundle is ``specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`` with ``SPEC-<slug>``, ``PLAN-<slug>`` and ``TASKS-<slug>``.
Each file carries devkit's skeleton marker as its first body line, so a workflow's ``not-skeleton`` check keeps the
stage open until the file is written for real. ``spec.md`` is the workflow anchor: it is bound to the workflow, and
the bound workflow is the only record of the work's ``task-kind`` (no ``kind`` field).

``create_spec`` creates a bundle without a proposal (``devkit spec new``): unlike ``devkit workflow new`` it writes
the document IDs the rules expect. ``spec.md``'s ``namespace`` names the document namespace the bundle belongs to;
without it the bundle is global. Its ``summary`` (one or two English sentences, ``RULE-document-summary``) is written
when given; a skeleton-marked ``spec.md`` is exempt from the rule until it is written.
"""

from __future__ import annotations

import errno
import os
import shutil
from collections.abc import Sequence
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from devkit.advisory import AdvisoryError
from devkit_agt.features.workflow import Binding, write_binding
from devkit_core.core.frontmatter import locate, scalar
from devkit_core.core.logs import get_logger
from devkit_dist.base.docs_layout import check_docs_root
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT
from devkit_docs.base.layout import SKELETON_MARKER
from devkit_docs.features.documents import DocumentIndex

from devkit_spec.base.axes import BUGFIX_WORKFLOW, DEFAULT_TASK_KIND, DEFAULT_WORKFLOW, spec_workflow
from devkit_spec.base.errors import (
    SpecExistsError,
    SpecSlugError,
    SpecUnboundNotice,
    SpecWorkflowError,
    SpecWriteError,
    SpecWrongBranchError,
)
from devkit_spec.features.policy import require_sdd
from devkit_spec.features.policy.repositories.branches import require_development_branch
from devkit_spec.features.proposals.services.body import CarriedProposal, ensure_ac_ids
from devkit_spec.features.proposals.usecases.binding import check_generated_binding, resolve_binding, unbound_guidance
from devkit_spec.features.proposals.usecases.scaffold import (
    bundle_dir,
    bundle_namespace,
    new_slug,
    require_summary,
    single_file,
)

SPEC_FILE = "spec.md"

_log = get_logger(__name__)


def text_value(value: object) -> str:
    """A frontmatter scalar as stripped text; ``""`` for nothing, a mapping or a list."""
    if value is None or isinstance(value, (dict, list)):
        return ""
    return str(value).strip()


def text_values(value: object) -> list[str]:
    """The non-empty items of a frontmatter list as text; ``[]`` for anything else."""
    return [text for item in value if (text := text_value(item))] if isinstance(value, list) else []


def mark_skeleton(content: str) -> str:
    """``content`` with the skeleton marker as the first body line, right after the frontmatter."""
    block = locate(content)
    if block is None:
        return content
    return content[: block.end] + SKELETON_MARKER + "\n" + content[block.end :]


def spec_dir(root: Path, slug: str, day: date) -> Path:
    return root / "specs" / day.strftime("%Y-%m") / f"{day.strftime('%Y%m%d')}-{slug}"


def _boundary_list(items: list[str]) -> str:
    return "".join(f"- `{item}`\n" for item in items)


_STORY_SECTION = """## 2. User Stories

- **US-1**: As a developer/agent, I want to implement {title} so that system capabilities are extended.

"""
# A defect is characterized, not told as a story (spec-specify references/bugfix.md, stage characterize).
_BUGFIX_SECTIONS = """## 2. Defect Characterization

- **Current behavior**: <trigger, environment and the observed wrong result, with evidence>
- **Expected behavior and its basis**: <the result the existing contract requires, citing its capability, invariant document, use case, ADR or test>
- **Behavior to preserve**: <call paths, input boundaries and contracts that must keep working, with their tests>
- **Reproduction conditions**: <the command, data and environment that reproduce the defect>

"""


def spec_files(
    slug: str,
    title: str,
    created: str,
    *,
    origin: str,
    carried: CarriedProposal | None = None,
    meta: dict[str, Any] | None = None,
    namespace: str | None = None,
    summary: str | None = None,
    target_docs_ref: str = "",
    bugfix: bool = False,
    aliases: Sequence[str] = (),
) -> dict[str, str]:
    """``spec.md``, ``plan.md`` and ``tasks.md`` of a spec bundle, each marked as a skeleton.

    ``bugfix`` gives ``spec.md`` the characterization sections of a defect (current, expected and preserved
    behavior, reproduction conditions) instead of a feature-style user story. ``origin`` opens the problem statement; ``carried`` fills the sections from a proposal body; ``meta`` is the
    proposal frontmatter (``depends_on``, ``target_area``, ``boundaries``); ``namespace`` and ``summary`` become
    ``spec.md``'s ``namespace`` and ``summary`` (none written when ``None``); ``aliases`` are ``spec.md``'s
    ``SPEC-`` aliases (none written when empty).
    """
    carried = carried or CarriedProposal()
    meta = meta or {}
    problem = origin + ("\n" + carried.problem if carried.problem else "\n")
    non_goals = carried.non_goals or "1. **Scope Excluded**: <what this change will not do>\n\n"
    acceptance, ac_ids = ensure_ac_ids(carried.acceptance)
    contract = (
        "\n## 5. Carried Proposal Contract\n\nProposal sections that mix validation scenarios with exclusions. Rewrite each scenario as an acceptance criterion and each exclusion as a non-goal while "
        "drafting.\n\n" + carried.contract
        if carried.contract
        else ""
    )
    notes = (
        f"\n## {6 if contract else 5}. Carried Proposal Notes\n\nSections of the proposal that did not map to a spec "
        "section. Trim or promote them while drafting; they are not contracts.\n\n" + carried.notes
        if carried.notes
        else ""
    )
    extra = f"\nnamespace: {scalar(namespace)}" if namespace else ""
    dependencies = meta.get("depends_on")
    if dependencies:
        extra += "\ndepends_on:" + "".join(f"\n  - {scalar(item)}" for item in dependencies)
    for name in ("decomposed_from", "supersedes"):
        value = text_value(meta.get(name))
        extra += f"\n{name}: {scalar(value)}" if value else ""
    if aliases:
        extra += "\naliases:" + "".join(f"\n  - {scalar(item)}" for item in aliases)
    summary_line = f"\nsummary: {scalar(summary)}" if summary else ""
    spec = f"""---
id: SPEC-{slug}
title: {scalar(title)}{summary_line}
status: planned
created: {created}{extra}
related_capabilities: []
related_usecases: []
---

# [SPEC-{slug}] {title}

## 1. Problem Statement & Motivation

{problem}{_BUGFIX_SECTIONS if bugfix else _STORY_SECTION.format(title=title)}## 3. Non-Goals

{non_goals}## 4. Acceptance Criteria & Behavioral Contracts

{acceptance}{contract}{notes}"""

    target_area = text_value(meta.get("target_area")) or "<target area>"
    boundaries = meta.get("boundaries")
    boundaries = boundaries if isinstance(boundaries, dict) else {}
    owns, excludes = text_values(boundaries.get("owns")), text_values(boundaries.get("excludes"))
    planned = ""
    if owns:
        planned = "\n### Planned Boundaries:\n" + _boundary_list(owns)
        if excludes:
            planned += "\n### Excluded Boundaries:\n" + _boundary_list(excludes)
    plan = f"""---
id: PLAN-{slug}
spec: SPEC-{slug}
---

# Technical Plan: `SPEC-{slug}` {title}

## 1. Architecture Overview & Impact
- Target Area: {target_area}{target_docs_ref}

## 2. Component Breakdown & Interface Contracts
{planned}
## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
"""

    task_boundary = ", ".join(owns) if owns else target_area
    tasks = f"""---
id: TASKS-{slug}
spec: SPEC-{slug}
plan: PLAN-{slug}
---

# Task Breakdown: `SPEC-{slug}` {title}

## Phase 1: Implementation
- [ ] **Task 1.1**: Core Implementation
  - **_Boundary**: {task_boundary}
  - _Requirements: {", ".join(ac_ids)}_
  - **Verification**: <command that verifies the task>
"""
    return {
        name: mark_skeleton(content) for name, content in ((SPEC_FILE, spec), ("plan.md", plan), ("tasks.md", tasks))
    }


def handoff_binding(
    root: Path, kind: str | None, proposal: str, *, required: bool
) -> tuple[Binding | None, AdvisoryError | None]:
    """Apply the same workflow prerequisites before creating a worktree and before transferring the proposal."""
    explicit = spec_workflow(kind) if kind and kind != DEFAULT_TASK_KIND else None
    return resolve_binding(root, explicit, proposal, field="task_kind", required=required)


def spec_only(binding: Binding | None) -> bool:
    """Whether a bundle bound to ``binding`` starts with ``spec.md`` alone: ``sdd-spec-bugfix`` writes the plan and
    tasks in its ``plan-tasks`` stage, after the defect is characterized."""
    return binding is not None and binding.workflow == BUGFIX_WORKFLOW


# Only individual outputs are removed on failure. None records a directory we created.
Written = dict[Path, tuple[int, int, int, int] | None]


def _revision(path: Path) -> tuple[int, int, int, int]:
    info = path.lstat()
    return info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns


def write_output(path: Path, content: str, written: Written) -> None:
    """Record a new output, including a partial write if interrupted."""
    if os.path.lexists(path):
        raise FileExistsError(path)
    try:
        path.write_text(content, encoding="utf-8")
    finally:
        if os.path.lexists(path):
            written[path] = _revision(path)


def write_spec_bundle(
    root: Path, directory: Path, files: dict[str, str], binding: Binding | None, written: Written
) -> None:
    """Create ``directory`` (recorded in ``written``), write ``files`` and bind ``spec.md``."""
    check_generated_binding(root, directory / SPEC_FILE, files[SPEC_FILE], binding)
    make_dirs(directory, written)
    for name, content in files.items():
        write_output(directory / name, content, written)
    if binding is not None:
        anchor = directory / SPEC_FILE
        write_binding(anchor, binding)
        written[anchor] = _revision(anchor)


def make_dirs(path: Path, written: Written) -> None:
    """Record each newly created directory so rollback only removes it when empty."""
    if path.exists():
        return
    make_dirs(path.parent, written)
    try:
        path.mkdir()
        written[path] = None
    except FileExistsError:
        raise
    except BaseException:
        with suppress(OSError):
            path.rmdir()
        raise


def move_path(
    source: Path,
    destination: Path,
    written: Written,
    moved: list[tuple[Path, Path]],
    leftovers: list[Path],
) -> None:
    """Move ``source`` to the absent ``destination`` so that ``roll_back`` undoes it whichever step fails.

    Record a rename before attempting it so an interrupt after it is reversible. Across filesystems
    record only copy destinations from the source tree. Originals stay until guarded retirement.
    """
    if os.path.lexists(destination):
        raise FileExistsError(destination)
    moved.append((destination, source))
    try:
        os.rename(source, destination)
    except OSError as exc:
        moved.pop()
        if exc.errno != errno.EXDEV:
            raise
    else:
        return
    tree = source.is_dir() and not source.is_symlink()
    copies = [destination]
    if tree:
        copies.extend(destination / path.relative_to(source) for path in source.rglob("*"))
    try:
        if tree:
            shutil.copytree(source, destination, symlinks=True)
        else:
            shutil.copy2(source, destination, follow_symlinks=False)
    finally:
        for path in copies:
            if os.path.lexists(path):
                written[path] = None if path.is_dir() and not path.is_symlink() else _revision(path)
    leftovers.append(source)


def _relocate(path: Path, moves: Sequence[tuple[Path, Path]]) -> Path:
    """Where ``path`` is after ``moves`` (``(source, destination)`` in the order they ran) carried it or a parent."""
    for source, destination in moves:
        if path == source or path.is_relative_to(source):
            path = destination / path.relative_to(source)
    return path


def roll_back(written: Written, moved: Sequence[tuple[Path, Path]] = ()) -> list[str]:
    """Undo a failed write: move each ``(new, old)`` of ``moved`` back, newest first, then remove what was written,
    newest first; returns what could not be undone (also logged), ``[]`` when everything was.

    A written path a move-back carried along (a directory ``make_dirs`` created inside a moved directory) is followed
    to where it went. Only unchanged outputs and empty directories are removed. A
    written directory that holds something whose move-back failed is never removed, so nothing moved is lost; such a
    path is reported where it is after the later move-backs, which may have carried it along too.
    """
    problems: list[str] = []
    back: list[tuple[Path, Path]] = []
    # A path left at its new location, where it should have gone, why not, and how many move-backs ran before it.
    stuck: list[tuple[Path, Path, OSError, int]] = []
    for new, old in reversed(moved):
        if not os.path.lexists(new) and os.path.lexists(old):
            continue  # interrupted before the rename: the source never left
        try:
            if os.path.lexists(old):
                raise FileExistsError("source path was recreated")
            shutil.move(new, old)
        except OSError as exc:
            stuck.append((new, old, exc, len(back)))
        else:
            back.append((new, old))
    kept = [_relocate(path, back[ran:]) for path, _, _, ran in stuck]
    for here, (_, old, exc, _) in zip(kept, stuck, strict=True):
        problems.append(f"{here} could not be moved back to {old}: {exc}")
    for path, revision in reversed(written.items()):
        here = _relocate(path, back)
        holding = [item for item in kept if item == here or item.is_relative_to(here)]
        try:
            if holding:
                problems.append(f"{here} was kept: it holds {', '.join(map(str, holding))}, not moved back")
            elif not os.path.lexists(here):
                continue
            elif revision is None:
                here.rmdir()
            elif _revision(here) != revision:
                problems.append(f"{here} was kept: it changed after creation")
            else:
                here.unlink()
        except OSError as exc:
            problems.append(f"{here} could not be removed: {exc}")
    for problem in problems:
        _log.info("roll-back: %s", problem)
    return problems


@dataclass
class CreatedSpec:
    """A spec bundle created without a proposal: its ``id``, directory (workspace-relative) and bound workflow."""

    id: str
    dir: str
    workflow: str | None
    namespace: str | None = None
    notices: list[AdvisoryError] = field(default_factory=list)

    @property
    def next_command(self) -> str | None:
        return f"{DEVKIT} workflow next --unit {self.dir}" if self.workflow else None

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "dir": self.dir,
            "workflow": self.workflow,
            "namespace": self.namespace,
            "next_command": self.next_command,
            "notices": [notice.to_dict() for notice in self.notices],
        }


def create_spec(
    root: Path,
    slug: str,
    *,
    title: str | None = None,
    workflow: str | None = None,
    namespace: str | None = None,
    summary: str | None = None,
    day: date | None = None,
    cwd: Path | None = None,
    task_context: str | None = None,
) -> CreatedSpec:
    """Create ``specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`` under the workspace ``root`` and bind ``spec.md``.

    ``workflow`` defaults to ``sdd-spec-feature``. Identified work requires a valid binding. Legacy callers
    get an unbound bundle with a ``SPEC_UNBOUND`` notice if that default is unavailable. An ``sdd-spec-bugfix``
    bundle gets only ``spec.md`` (``spec_only``). Its workflow writes the plan and tasks.
    ``summary`` is written to ``spec.md`` only when given; ``namespace`` when given, else the namespace ``cwd`` lies
    in (``bundle_namespace``, reported on the result). Raises before writing:
    ``SpecSlugError``, ``SpecWrongBranchError`` (in Git, a checkout not on ``dev-<slug>``), ``ArgumentError`` (a ``namespace`` that is neither ``global`` nor registered, a ``summary``
    that is empty or not English), ``SpecExistsError``
    (``SPEC-<slug>`` or ``PROP-<slug>`` is declared, a proposal of the slug exists, or the directory exists),
    ``SpecWorkflowError`` (an explicit workflow that does not resolve or validate). A failure while writing removes
    what was written, then raises ``SpecWriteError``, or the ``AdvisoryError`` itself when the failure was one (such
    as a ``FrontmatterError`` binding ``spec.md``) and the roll-back was complete; what the roll-back could not remove is
    in the ``SpecWriteError`` details. An interrupt also removes what was written and propagates unchanged.
    """
    require_sdd(root, task_context=task_context)
    root = root.resolve()
    slug = new_slug(slug.strip().removeprefix("SPEC-"), error=SpecSlugError)
    require_development_branch(root, slug, "devkit spec new", SpecWrongBranchError)
    namespace, reported = bundle_namespace(root, namespace, cwd)
    check_docs_root(root / "docs")
    if namespace and namespace != "global":
        check_docs_root(root / "docs/packages" / namespace)
    summary = require_summary(summary)
    day = day or date.today()
    directory = spec_dir(root, slug, day)
    index = DocumentIndex.load(root)
    taken = [d.path for document_id in (f"SPEC-{slug}", f"PROP-{slug}") for d in index.declares(document_id)]
    taken += [
        path.relative_to(root).as_posix()
        for path in (bundle_dir(root, slug), single_file(root, slug), directory)
        if path.exists()
    ]
    if taken:
        taken = list(dict.fromkeys(taken))
        proposal = any("/proposals/" in path for path in taken)
        raise SpecExistsError(
            f"slug {slug} is taken: {', '.join(taken)}",
            target_files=taken,
            fix="Choose an unused slug"
            + (f"; hand the proposal off with `{DEVKIT} spec proposal handoff {slug}` instead" if proposal else ""),
        )
    binding, unbound = resolve_binding(
        root, workflow, "--workflow", field="--workflow", required=task_context is not None, error=SpecWorkflowError
    )

    title = (title or "").strip() or slug
    files = spec_files(
        slug,
        title,
        day.isoformat(),
        origin="<Describe the problem, who has it and why it matters now.>\n",
        namespace=namespace,
        summary=summary,
        bugfix=spec_only(binding),
    )
    if spec_only(binding):
        # sdd-spec-bugfix writes plan.md and tasks.md in its plan-tasks stage; a skeleton tasks.md would have to match the
        # characterized spec's criteria for the characterize stage's lint-clean exit.
        files = {SPEC_FILE: files[SPEC_FILE]}
    written: Written = {}
    try:
        write_spec_bundle(root, directory, files, binding, written)
    except BaseException as exc:
        # A partial bundle would refuse the rerun with SpecExistsError.
        problems = roll_back(written)
        if not isinstance(exc, Exception) or (isinstance(exc, AdvisoryError) and not problems):
            raise
        what = (
            "the files it wrote were removed"
            if not problems
            else "the roll-back was incomplete; inspect the paths in the details before retrying"
        )
        raise SpecWriteError(f"creating SPEC-{slug} failed; {what}", str(exc), *problems) from exc
    rel = directory.relative_to(root).as_posix()
    created = CreatedSpec(
        id=f"SPEC-{slug}", dir=rel, workflow=binding.workflow if binding else None, namespace=reported
    )
    if unbound is not None:
        fix, choices = unbound_guidance(root, rel, DEFAULT_WORKFLOW)
        created.notices.append(
            SpecUnboundNotice(
                f"SPEC-{slug} is not bound to a workflow: {DEFAULT_WORKFLOW} is not available ({unbound.code})",
                *choices,
                target_files=[f"{rel}/{SPEC_FILE}"],
                fix=fix,
            )
        )
    return created
