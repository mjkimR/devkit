"""Observe one pinned source, with explicit identity, base and missing-layer evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Any

from devkit_core.core import GitError
from devkit_core.core.frontmatter import parse
from devkit_dist.base.docs_layout import previous_path
from devkit_docs.base.errors import EntrypointsPathError
from devkit_docs.base.layout import PROPOSAL_FILE, is_proposal_anchor
from devkit_docs.utils.paths import normalize

from devkit_spec.base.branches import PLANNING_PREFIX
from devkit_spec.base.units import is_spec_dir, proposal_unit
from devkit_spec.features.policy.repositories.branches import base_marker_key, unit_marker_key
from devkit_spec.features.scope.models.deadline import Deadline
from devkit_spec.features.scope.models.model import (
    Granularity,
    Record,
    ScopePath,
    ScopeSet,
    Source,
    Stage,
    Unresolved,
)
from devkit_spec.features.scope.models.observation import Candidate, Observation
from devkit_spec.features.scope.repositories.collection_git import optional, text
from devkit_spec.features.scope.repositories.source import FilesystemReader, ReaderPath, TreeReader
from devkit_spec.features.scope.services.declarations import from_proposal, from_spec
from devkit_spec.features.scope.services.inventory import ACTIVITY

ACTIVE = {"planned", "draft", "reviewing", "accepted", "active", "in-progress", "in_progress"}


def task_key(namespace: str, identity: str, unit: str) -> str:
    return json.dumps([namespace, identity, unit], separators=(",", ":"))


def identify(
    candidate: Candidate, reader: TreeReader | FilesystemReader, root: Path, deadline: Deadline
) -> tuple[str, dict[str, Any]]:
    unit = ""
    if candidate.branch and candidate.ref.startswith("refs/heads/"):
        marker = optional(root, "config", "--local", "--get", unit_marker_key(candidate.branch), deadline=deadline)
        if marker:
            # A stale marker cannot silently fall back to another unit.
            unit = normalize(marker)
    if not unit and candidate.record is not None:
        unit = normalize(candidate.record.spec)
    if not unit:
        match = ACTIVITY.fullmatch(candidate.branch)
        if not match:
            raise ValueError("identity-ambiguous")
        slug = match[1]
        # Exact ``<date>-<slug>`` only: ``dev-cleanup`` never claims ``20261001-hook-cleanup``.
        bundle = proposal_unit(ReaderPath(reader), slug)
        if isinstance(reader, TreeReader):
            paths = list(reader.entries)
        else:
            paths = []
            # Only exact slug candidates; do not scan every historical spec in a shared checkout.
            for prefix in ("specs",):
                directory = reader.root / prefix
                if directory.is_dir():
                    for path in directory.glob(f"*/*-{slug}/spec.md"):
                        deadline.check("scope unit discovery")
                        if is_spec_dir(path.parent.name, slug):
                            paths.append(path.relative_to(reader.root).as_posix())
            paths.append(f"{bundle}/{PROPOSAL_FILE}")
        specs = [
            p.rsplit("/", 1)[0]
            for p in paths
            if p.endswith("/spec.md") and is_spec_dir(PurePosixPath(p).parent.name, slug)
        ]
        proposals = [bundle] if reader.kind(f"{bundle}/{PROPOSAL_FILE}") is Granularity.FILE else []
        units = sorted(set(specs or proposals))
        if len(units) != 1:
            raise ValueError("identity-ambiguous")
        unit = units[0]
    proposal = is_proposal_anchor(f"{unit}/{PROPOSAL_FILE}")
    if proposal:
        # An exact layout move preserves the branch and registered slug, even with an older path marker.
        unit = proposal_unit(ReaderPath(reader), unit.rsplit("PROP-", 1)[1])
    anchor = f"{unit}/{PROPOSAL_FILE if proposal else 'spec.md'}"
    meta = parse(reader.read(anchor)).data or {}
    if "approach" in meta:
        raise ValueError("identity-ambiguous")
    identity = meta.get("id")
    if not isinstance(identity, str) or not identity or meta.get("status") not in ACTIVE | {"completed", "rejected"}:
        raise ValueError("identity-ambiguous")
    match = ACTIVITY.fullmatch(candidate.branch)
    if match:
        expected = f"{'PROP' if proposal else 'SPEC'}-{match[1]}"
        exact = is_spec_dir(PurePosixPath(unit).name, match[1])
        if identity != expected or (not proposal and not exact):
            raise ValueError("identity-ambiguous")
        if candidate.branch.startswith(PLANNING_PREFIX) and not proposal:
            raise ValueError("identity-ambiguous")
    if candidate.record is not None and previous_path(candidate.record.spec) != previous_path(unit):
        raise ValueError("identity-ambiguous")
    return unit, meta


def declarations(reader: TreeReader | FilesystemReader, unit: str) -> ScopeSet:
    path = ReaderPath(reader)
    if is_proposal_anchor(f"{unit}/{PROPOSAL_FILE}"):
        return from_proposal(path, unit.rsplit("PROP-", 1)[1])
    return from_spec(path, unit)


def select_base(
    root: Path, candidate: Candidate, explicit: str | None, record: Record | None, deadline: Deadline
) -> tuple[str, str]:
    if explicit:
        return explicit, "explicit"
    if candidate.ref.startswith("refs/heads/"):
        marked = optional(root, "config", "--local", "--get", base_marker_key(candidate.branch), deadline=deadline)
        if marked:
            return marked, "branch.devkitBase"
    if record is not None and record.base_ref:
        return record.base_ref, "registration"
    hints: set[str] = set()
    if candidate.ref.startswith("refs/remotes/"):
        remote = candidate.ref.split("/", 3)[2]
        head = optional(root, "symbolic-ref", "--quiet", f"refs/remotes/{remote}/HEAD", deadline=deadline)
        if head:
            hints.add(head)
    # The main worktree HEAD lives in the common directory even when invoked in a linked checkout.
    common = text(root, "rev-parse", "--path-format=absolute", "--git-common-dir", deadline=deadline)
    main = optional(Path(common), "symbolic-ref", "--quiet", "HEAD", deadline=deadline)
    if main and not ACTIVITY.fullmatch(main.removeprefix("refs/heads/")):
        hints.add(main)
    resolved = {optional(root, "rev-parse", "--verify", f"{h}^{{commit}}", deadline=deadline): h for h in hints}
    resolved.pop("", None)
    if len(resolved) != 1:
        return "", "unknown"
    return next(iter(resolved.values())), "integration-hint"


def planning(observation: Observation) -> bool:
    """Whether ``observation`` is a Planning activity: a proposal unit on a ``plan-*`` ref or worktree.

    The unit kind comes from ``provenance.unit``, never from ``task_key``, which snapshots and duplicate anchors leave
    empty. A proposal on a ``dev-*`` source (a handoff before its first commit), a spec unit, a snapshot and an
    observation without a unit are not Planning (``CAP-COLL-work-scope-registry`` 4.9).
    """
    provenance = observation.provenance
    unit = provenance.get("unit") or ""
    ref = provenance.get("ref") or ""
    return (
        provenance.get("source") in {"ref", "worktree"}
        and is_proposal_anchor(f"{unit}/{PROPOSAL_FILE}")
        and ref.rsplit("/", 1)[-1].startswith(PLANNING_PREFIX)
    )


def discard_base(root: Path, candidate: Candidate, base_ref: str, deadline: Deadline) -> bool:
    """Whether ``base_ref`` names the candidate itself: its own full ref or a tracking peer of the same branch.

    A base whose commit merely equals the tip is still a base (an empty range); one that does not resolve to a ref
    (a commit ID, an ambiguous name) is kept as a commit.
    """
    full = optional(root, "rev-parse", "--symbolic-full-name", base_ref, deadline=deadline)
    if not full:
        return False
    if full == candidate.ref:
        return True
    branch = candidate.branch
    if not branch:
        return False
    # Exact names under each configured remote, so a slash in a worktree branch or a remote name never confuses
    # peers; a ref candidate's branch is its last segment, which is whole for slash-free plan-*/dev-* names.
    remotes = optional(root, "remote", deadline=deadline).splitlines()
    return full in {f"refs/heads/{branch}", *(f"refs/remotes/{remote}/{branch}" for remote in remotes)}


def committed(root: Path, tip: str, base: str, cap: str, deadline: Deadline) -> tuple[list[str], list[Unresolved], str]:
    issues: list[Unresolved] = []
    fork = ""
    if base:
        forks = optional(root, "merge-base", "--all", base, tip, deadline=deadline).splitlines()
        if len(forks) == 1:
            fork = forks[0]
    if not fork:
        issues.append(Unresolved(base, "unknown-base", Source.OBSERVED))
    if not cap:
        start = fork
    else:
        start = cap
        if fork and optional(root, "merge-base", cap, fork, deadline=deadline) == cap:
            start = fork
    if not start:
        return [], issues, ""
    try:
        changed = text(
            root, "diff", "--name-only", "--no-renames", "--relative", "-z", start, tip, deadline=deadline
        ).split("\0")
        if cap and fork and optional(root, "merge-base", fork, cap, deadline=deadline) != fork and start == cap:
            other = set(
                text(
                    root, "diff", "--name-only", "--no-renames", "--relative", "-z", fork, tip, deadline=deadline
                ).split("\0")
            )
            changed = [p for p in changed if p in other]
    except GitError:
        return [], [*issues, Unresolved(start, "unknown-base", Source.OBSERVED)], start
    return [p for p in changed if p], issues, start


def add_paths(scope: ScopeSet, paths: list[str], reader: TreeReader | FilesystemReader, deadline: Deadline) -> None:
    seen = {p.path for p in scope.observed}
    for path in paths:
        deadline.check("scope observed paths")
        try:
            path = normalize(path)
        except EntrypointsPathError:
            scope.unresolved.append(Unresolved(path, "invalid-path", Source.OBSERVED))
            continue
        if path not in seen:
            seen.add(path)
            try:
                kind = reader.kind(path)
            except OSError:
                # A changed path that escapes the worktree or is not a regular file or directory is still observed.
                kind = Granularity.UNKNOWN
            scope.observed.append(ScopePath(path, kind, Source.OBSERVED, Stage.BUILD))


def dirty(root: Path, deadline: Deadline) -> list[str]:
    paths: list[str] = []
    for args in (
        ("diff", "--name-only", "--no-renames", "--relative", "-z", "--cached"),
        ("diff", "--name-only", "--no-renames", "--relative", "-z"),
        ("ls-files", "--others", "--exclude-standard", "-z"),
    ):
        paths.extend(p for p in text(root, *args, deadline=deadline).split("\0") if p)
    return paths


def fingerprint(root: Path, deadline: Deadline) -> str:
    raw = text(root, "rev-parse", "HEAD", deadline=deadline) + text(
        root, "status", "--porcelain=v1", "-z", deadline=deadline
    )
    return hashlib.sha256(raw.encode("utf-8", errors="surrogateescape")).hexdigest()


def semantic_key(observation: Observation) -> str:
    p = observation.provenance
    scope = observation.scope.to_dict()
    scope.pop("id", None)
    return json.dumps(
        [
            observation.task_key,
            p.get("sha"),
            p.get("base_sha"),
            p.get("cap"),
            p.get("range_method"),
            scope,
            observation.missing_layers,
        ],
        sort_keys=True,
    )
