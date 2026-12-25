"""Derive inspection inputs from Git records, never from uncommitted documents."""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath
from typing import Any

from devkit_agt.features.workflow.services.envelope import Envelopes, collect_envelopes, is_envelope_name
from devkit_agt.features.worktree import BASE_KEY, UNIT_KEY, branch_marker, locate
from devkit_core.base.errors import ArgumentError
from devkit_core.core import GitError, run_git, run_git_text
from devkit_core.core.frontmatter import parse
from devkit_dist.base.docs_layout import grouped_path, previous_path, select_grouped
from devkit_docs.base.layout import PROPOSAL_FILE, is_proposal_anchor

from devkit_spec.base.axes import PROPOSAL_WORKFLOW, SPEC_WORKFLOW_PREFIX
from devkit_spec.base.branches import is_activity_branch
from devkit_spec.base.errors import (
    SpecError,
    WorkerBaseUnresolvedError,
    WorkerHeadUnresolvedError,
    WorkerScopeUnresolvedError,
    WorkerUnitUnresolvedError,
)
from devkit_spec.base.units import PROPOSAL_UNIT, SPEC_UNIT
from devkit_spec.features.delivery.usecases.attach import attach_check
from devkit_spec.features.entrypoints.repositories.bundle import NOT_APPLICABLE, parse_boundaries, parse_targets


def files(root: Path, revision: str, prefix: str = "") -> list[str]:
    return [
        p
        for p in run_git(root, "ls-tree", "-rz", "--name-only", revision, "--", prefix or ".")
        .decode("utf-8", errors="surrogateescape")
        .split("\0")
        if p
    ]


def read(root: Path, revision: str, path: str) -> str:
    return run_git(root, "show", f"{revision}:{path}").decode("utf-8")


def records(root: Path, revision: str, unit: str) -> Envelopes:
    prefix = f"{unit}/envelopes/"
    return collect_envelopes(
        (Path(p).name, lambda p=p: read(root, revision, p))
        for p in files(root, revision, prefix)
        if "/" not in p.removeprefix(prefix) and is_envelope_name(Path(p).name)
    )


def added(root: Path, revision: str, path: str, error: type[SpecError]) -> str:
    commits = run_git_text(root, "log", "--format=%H", "--diff-filter=A", revision, "--", path).splitlines()
    if len(commits) != 1:
        raise error(f"{path} has {len(commits)} adding commits")
    return commits[0]


def prefix(value: str) -> str:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or any(c in value for c in "*?[]\\\x00"):
        raise WorkerScopeUnresolvedError(f"Scope entry is not a literal repository-relative path: {value!r}")
    return path.as_posix().rstrip("/")


def unit_path(root: Path, value: str) -> str:
    path = Path(value)
    if path.is_absolute():
        try:
            value = path.relative_to(root).as_posix()
        except ValueError as exc:
            raise WorkerUnitUnresolvedError("Unit is outside the worktree") from exc
    if ".." in PurePosixPath(value).parts or value in ("", "."):
        raise WorkerUnitUnresolvedError("Unit must name a directory within the worktree")
    return PurePosixPath(value).as_posix()


def derive_unit(root: Path, tip: str, branch: str | None) -> tuple[str, str]:
    if not branch:
        raise WorkerUnitUnresolvedError("Detached HEAD has no activity unit")
    marked = branch_marker(root, branch, UNIT_KEY)
    if marked:
        unit = unit_path(root, marked)
        if is_proposal_anchor(f"{unit}/{PROPOSAL_FILE}"):
            paths = files(root, tip, "docs")
            grouped = select_grouped(path.removeprefix("docs/") for path in paths)
            unit = grouped_path(unit) if grouped else previous_path(unit)
        if not files(root, tip, unit):
            raise WorkerUnitUnresolvedError(f"Marked unit {unit} is absent at HEAD")
        return unit, "branch.devkitUnit"
    if not is_activity_branch(branch):
        raise WorkerUnitUnresolvedError(f"{branch} is not an activity branch")
    candidates = []
    for path in files(root, tip):
        directory, _, name = path.rpartition("/")
        if name not in ("spec.md", PROPOSAL_FILE):
            continue
        match = SPEC_UNIT.fullmatch(directory) or PROPOSAL_UNIT.fullmatch(directory)
        if match and match["slug"] == branch.split("-", 1)[1] and not attach_check(root, branch, directory, tip):
            candidates.append(directory)
    # A handed-off spec supersedes its carried proposal directory.
    specs = [p for p in candidates if SPEC_UNIT.fullmatch(p)]
    candidates = specs or candidates
    if len(candidates) != 1:
        raise WorkerUnitUnresolvedError(f"{branch} corresponds to {len(candidates)} committed units")
    return candidates[0], "activity-branch"


def derive_base(
    root: Path, tip: str, unit: str, workers: list[str], branch: str | None, base_checkout: Path | None
) -> tuple[str, str]:
    if len(workers) > 1:
        previous = added(root, tip, workers[-2], WorkerBaseUnresolvedError)
        loaded = records(root, previous, unit)
        if loaded.errors:
            raise WorkerBaseUnresolvedError("Previous committed envelopes are malformed")
        problems = loaded.unresolved_problems()
        if problems:
            bases = {e.diff_base for e in problems}
            if "" in bases or len(bases) != 1:
                raise WorkerBaseUnresolvedError("Unresolved problems have missing or conflicting range bases")
            return bases.pop(), "previous-blocked-range"
        return previous, "previous-worker-commit"
    base_branch = branch_marker(root, branch, BASE_KEY) if branch else ""
    if not base_branch and base_checkout:
        base_branch = run_git_text(base_checkout, "symbolic-ref", "--quiet", "--short", "HEAD")
    if not base_branch or base_branch == branch:
        raise WorkerBaseUnresolvedError("No distinct base branch is recorded")
    bases = run_git_text(root, "merge-base", "--all", tip, base_branch).splitlines()
    if len(bases) != 1:
        raise WorkerBaseUnresolvedError("The base branch has no single merge base")
    return bases[0], "branch-merge-base"


def derive_scope(root: Path, tip: str, unit: str, base: str) -> list[dict[str, Any]]:
    paths = files(root, tip)
    anchor = f"{unit}/spec.md" if f"{unit}/spec.md" in paths else f"{unit}/{PROPOSAL_FILE}"
    text = read(root, tip, anchor)
    workflow = (parse(text).data or {}).get("workflow", "")
    entries: list[dict[str, Any]] = [{"path": unit, "source": "unit"}]
    if workflow == PROPOSAL_WORKFLOW:
        # Planning writes its proposal directory only; rule drafts stay in target-docs.md (ADR-blueprint-held-direction).
        return entries
    if not isinstance(workflow, str) or not workflow.startswith(SPEC_WORKFLOW_PREFIX):
        raise WorkerScopeUnresolvedError(f"Unsupported workflow: {workflow}")
    for task in parse_boundaries(read(root, tip, f"{unit}/tasks.md")):
        extensions = {e.path: e.reason for e in task.extensions}
        entries.extend(
            {
                "path": prefix(p),
                "source": "boundary",
                "task": task.index,
                **({"extension": {"reason": extensions[p]}} if p in extensions else {}),
            }
            for p in task.values
            if p.strip().lower() not in NOT_APPLICABLE
        )
    parts = PurePosixPath(unit).parts
    docs = PurePosixPath(*parts[:-3], "docs").as_posix() + "/"
    grouped = select_grouped(p.removeprefix(docs) for p in paths if p.startswith(docs))
    materials = grouped_path("docs/materials") if grouped else "docs/materials"
    entries.append({"path": str(PurePosixPath(*parts[:-3], materials, *parts[-2:])), "source": "materials"})
    reconcile = f"{unit}/reconcile.md"
    if reconcile in paths:
        for target in parse_targets(read(root, tip, reconcile), reconcile):
            if target.file.strip():
                entries.append({"path": prefix(target.file.strip()), "source": "reconcile"})
    base_paths = set(files(root, base))
    section = re.search(r"(?im)^## [^\n]*Source feedback[^\n]*\n(.*?)(?=^## |\Z)", text, re.DOTALL)
    for identifier in sorted(set(re.findall(r"\bFB-[a-z0-9-]+", section[1] if section else ""))):
        matches = []
        for path in paths:
            if (
                "/feedback/" in path
                and path.endswith(".md")
                and (
                    Path(path).stem == identifier.removeprefix("FB-")
                    or re.sub(r"^\d{8}-", "", Path(path).stem) == identifier.removeprefix("FB-")
                )
                and (parse(read(root, tip, path)).data or {}).get("id") == identifier
            ):
                matches.append(path)
        if len(matches) != 1:
            raise WorkerScopeUnresolvedError(f"{identifier} resolves to {len(matches)} feedback files")
        path = matches[0]
        status = (parse(read(root, tip, path)).data or {}).get("status")
        completed_source = False
        if status == "resolved" and path in base_paths:
            original = parse(read(root, base, path)).data or {}
            completed_source = original.get("id") == identifier and original.get("status") == "open"
        if status == "open" or completed_source:
            entries.append({"path": path, "source": "source-feedback", "id": identifier})
    return entries


def inputs(
    root: Path, unit: str | None, base: str | None, head: str | None, base_checkout: str | None, rules_base: str | None
) -> tuple[Path, str, dict[str, Any]]:
    position = locate(root)
    root = position.root
    tip = run_git_text(root, "rev-parse", "HEAD")
    checkout = Path(base_checkout).resolve() if base_checkout else position.base if position.linked else None
    chosen_unit, unit_source = (unit_path(root, unit), "argument") if unit else derive_unit(root, tip, position.branch)
    if not files(root, tip, chosen_unit):
        raise WorkerUnitUnresolvedError(f"{chosen_unit} does not exist in committed HEAD")
    workers = sorted(
        (p for p in files(root, tip, f"{chosen_unit}/envelopes/") if re.fullmatch(r"worker-\d+\.yaml", Path(p).name)),
        key=lambda p: int(Path(p).stem.split("-")[-1]),
    )
    if head:
        chosen_head, head_source = head, "argument"
    elif workers:
        chosen_head, head_source = added(root, tip, workers[-1], WorkerHeadUnresolvedError), "latest-worker-commit"
    else:
        raise WorkerHeadUnresolvedError("No committed worker envelope")
    try:
        chosen_base, base_source = (
            (base, "argument") if base else derive_base(root, tip, chosen_unit, workers, position.branch, checkout)
        )
        if rules_base is not None:
            chosen_rules_base, rules_source = rules_base, "argument"
        elif (position.branch and branch_marker(root, position.branch, BASE_KEY)) or checkout:
            chosen_rules_base, rules_source = derive_base(root, tip, chosen_unit, [], position.branch, checkout)
        else:
            chosen_rules_base, rules_source = chosen_base, "audit-base-fallback"
    except GitError as exc:
        raise WorkerBaseUnresolvedError(exc.message) from exc
    resolved = {}
    for name, value, source in (
        ("unit", chosen_unit, unit_source),
        ("base", chosen_base, base_source),
        ("head", chosen_head, head_source),
        ("rules_base", chosen_rules_base, rules_source),
    ):
        if name != "unit":
            try:
                value = run_git_text(root, "rev-parse", "--verify", "--end-of-options", f"{value}^{{commit}}")
            except GitError as exc:
                raise ArgumentError(
                    f"Unknown {name} commit: {value}", fix=f"Pass --{name.replace('_', '-')} with a valid commit"
                ) from exc
        resolved[name] = {"value": value, "source": source}
    resolved["base_checkout"] = {
        "value": str(checkout) if checkout else None,
        "source": "argument" if base_checkout else "registered-worktree" if checkout else "base-checkout",
    }
    return root, tip, resolved
