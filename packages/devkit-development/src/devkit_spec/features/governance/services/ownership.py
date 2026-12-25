"""Evidence for retiring a retained SDD proposal in an exact Git snapshot."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from functools import cached_property
from pathlib import Path
from typing import Any

import yaml
from devkit_agt.features.rules import RuleContext, Snapshot, workflow_ids
from devkit_agt.features.workflow import DecisionRecordError, parse_record
from devkit_core.core import FrontmatterError, GitError, run_git
from devkit_core.core.frontmatter import parse
from devkit_core.core.git import run_git_result
from devkit_core.core.yaml import safe_load
from devkit_dist.base.docs_layout import grouped_path, previous_path
from devkit_docs.base.layout import is_proposal_anchor, is_spec_anchor, unnamespaced
from devkit_docs.features.documents.services.workspace import classify_workspace
from devkit_docs.features.governance import document_index

from devkit_spec.base.axes import DEFAULT_TASK_KIND, PROPOSAL_WORKFLOW, TASK_KINDS, is_sdd_owned, spec_workflow
from devkit_spec.base.units import PROPOSAL_ROOTS
from devkit_spec.features.governance.services.retirement import retirement_matches

PROPOSAL = re.compile(r"docs/(?:work/)?proposals/(PROP-([a-z0-9]+(?:-[a-z0-9]+)*))/proposal\.md")
_DECISION = re.compile(r"(\d{2,})-(.+)\.yaml")


@dataclass(frozen=True)
class Tree:
    """Read evidence from regular blobs in a tree, never the checkout or untracked files."""

    root: Path
    revision: str

    @cached_property
    def files(self) -> dict[str, str]:
        entries = run_git(self.root, "ls-tree", "-r", "-z", self.revision)
        files = {}
        for entry in entries.split(b"\0"):
            if entry:
                meta, _, name = entry.partition(b"\t")
                files[name.decode(errors="surrogateescape")] = meta.split()[0].decode()
        return files

    def read(self, path: str) -> str:
        if self.files.get(path) not in ("100644", "100755"):
            raise ValueError("missing or non-regular evidence")
        return run_git(self.root, "show", f"{self.revision}:{path}").decode()

    def metadata(self, path: str) -> dict[str, Any]:
        return parse(self.read(path)).data or {}

    def matches(self, names: set[str]) -> list[str]:
        patterns = [arg for name in names for arg in ("-e", name)]
        result = run_git_result(
            self.root, "grep", "-lzF", *patterns, self.revision, "--", "docs/*.md", "specs/*.md", ok_returncodes=(0, 1)
        )
        return [p.removeprefix(self.revision + ":") for p in result.stdout.decode().split("\0") if p]


def _prior(ctx: RuleContext) -> tuple[Tree, tuple[str, ...]] | None:
    """Compare snapshots with their pinned base and local checks and fixes with HEAD."""
    if ctx.snapshot is not None:
        return Tree(ctx.snapshot.root, ctx.snapshot.base), ctx.snapshot.changed
    root = ctx.workspace_root
    if not (root / ".git").exists():
        return None
    head = run_git_result(root, "rev-parse", "--verify", "--quiet", "HEAD", ok_returncodes=(0, 1))
    if head.returncode:
        return None
    tree = Tree(root, head.stdout.decode().strip())
    paths = run_git(root, "diff", "--no-renames", "--diff-filter=M", "--name-only", "-z", tree.revision, "--", "*.md")
    return tree, tuple(paths.decode(errors="surrogateescape").split("\0"))


def changed_ownership(ctx: RuleContext) -> set[str]:
    """Changing the header of an existing anchor cannot release formal ownership."""
    prior = _prior(ctx)
    if prior is None:
        return set()
    tree, paths = prior
    conflicts = set()
    for path in paths:
        if not (is_spec_anchor(path) or is_proposal_anchor(unnamespaced(path))) or path not in tree.files:
            continue
        current = document_index(ctx).workspaces.get(path)
        try:
            text = tree.read(path)
            before = parse(text).data or {}
        except (FrontmatterError, ValueError):
            if not current or current.kind != "formal":
                conflicts.add(path)
            continue
        try:
            after = ctx.cache.get_frontmatter(path) or {}
        except (FrontmatterError, OSError):
            conflicts.add(path)
            continue
        if is_sdd_owned(workflow_ids(before)) and not is_sdd_owned(workflow_ids(after)):
            conflicts.add(path)
        if current and current.kind in ("neutral", "adaptive"):
            previous = classify_workspace(tree.root, path, text=text, files=tree.files)
            if previous.kind != current.kind:
                conflicts.add(path)
        elif before.get("approach") == "adaptive-dev" and "approach" not in after:
            conflicts.add(path)
    return conflicts


def _declarations(root: Path) -> list[str]:
    # --show-scope -z emits alternating scope and value fields. Ignore local, global and system settings.
    raw = run_git_result(
        root, "config", "--show-scope", "-z", "--get-all", "devkit.retirement", ok_returncodes=(0, 1)
    ).stdout
    fields = raw.decode().split("\0")[:-1]
    return [value for scope, value in zip(fields[::2], fields[1::2], strict=True) if scope == "command"]


def _head(snapshot: Snapshot) -> str:
    head, tree = run_git(snapshot.root, "log", "-1", "--format=%H %T", "HEAD").decode().split()
    if tree != snapshot.tree:
        raise ValueError("stale snapshot")
    return head


def _deletions(snapshot: Snapshot, head: str, *pathspec: str) -> list[str]:
    """``<commit> <parents>`` of each commit between the snapshot's base and ``head`` that deletes ``pathspec``."""
    return (
        run_git(
            snapshot.root,
            "log",
            "--full-history",
            "--no-renames",
            "--diff-filter=D",
            "--format=%H %P",
            f"{snapshot.base}..{head}",
            "--",
            *pathspec,
        )
        .decode()
        .splitlines()
    )


def removed_proposals(snapshot: Snapshot) -> set[str]:
    """Include proposals created and removed between endpoints, invisible to a tree diff."""
    if snapshot.mode != "ci":
        return set()
    result = set()
    paths_to_check = [f"{prefix}/*/proposal.md" for prefix in PROPOSAL_ROOTS]
    for entry in _deletions(snapshot, _head(snapshot), *paths_to_check):
        commit, *parents = entry.split()
        for parent in parents:
            paths = (
                run_git(
                    snapshot.root,
                    "diff",
                    "--no-renames",
                    "--diff-filter=D",
                    "--name-only",
                    "-z",
                    parent,
                    commit,
                    "--",
                    *paths_to_check,
                )
                .decode(errors="surrogateescape")
                .split("\0")
            )
            for path in paths:
                if not PROPOSAL.fullmatch(path):
                    continue
                try:
                    source = parse(run_git(snapshot.root, "show", f"{parent}:{path}").decode()).data or {}
                except (FrontmatterError, UnicodeError):
                    continue
                if source.get("workflow") == PROPOSAL_WORKFLOW:
                    result.add(path)
    return result


def _deletion(snapshot: Snapshot, anchor: str) -> tuple[Tree, Tree, list[str]]:
    root = snapshot.root
    if snapshot.mode == "staged":
        return Tree(root, snapshot.base), Tree(root, snapshot.tree), _declarations(root)

    # A CI snapshot pins the HEAD tree and the merge-base commit. Pin HEAD once and
    # fail closed if it moved before history inspection. A later trailer cannot repair a deletion.
    head = _head(snapshot)
    [deletion] = _deletions(snapshot, head, anchor)
    commit, parent = deletion.split()
    trailers = (
        run_git(root, "show", "-s", "--format=%(trailers:key=Devkit-Retirement,valueonly)", commit)
        .decode()
        .splitlines()
    )
    return Tree(root, parent), Tree(root, commit), [value for value in trailers if value]


def _approval(tree: Tree, bundle: str, workflow: str) -> dict[str, Any] | None:
    """Latest non-cancelled plan acceptance, invalidated by a later proposal return."""
    prefix = bundle + "/decisions/"
    records = {}
    for path in tree.files:
        if not path.startswith(prefix) or not (match := _DECISION.fullmatch(path[len(prefix) :])):
            continue
        seq = int(match[1])
        # Workflow Decisions.segment(workflow, 0) excludes sequence zero.
        if seq == 0:
            continue
        record = safe_load(tree.read(path), source=path)
        if not isinstance(record, dict) or seq in records:
            return None
        request = record.get("request")
        if not isinstance(request, str) or request.replace(":", "-") != match[2]:
            return None
        records[seq] = match[0], record
    for seq, (name, record) in sorted(records.items(), reverse=True):
        if record.get("workflow") != workflow or record.get("action") == "cancel":
            continue
        request = record["request"]
        if workflow == PROPOSAL_WORKFLOW and request.startswith("return:"):
            return None
        if request == "gate:plan-accept":
            # The records come from the pinned blobs, never from the live checkout.
            try:
                decision = parse_record(record, name, seq)
            except DecisionRecordError:
                return None
            # The engine accepts any author and a note that is no text. Retirement needs both to be exact.
            exact = record.get("by") in ("user", "policy") and isinstance(record.get("note", ""), str)
            return record if decision.action == "accept" and exact else None
    return None


def _handoff(before: Tree, after: Tree, source: dict[str, Any], slug: str, final: Tree, directory: str) -> bool:
    kind = source.get("task_kind", DEFAULT_TASK_KIND)
    namespace = source.get("namespace", "global")
    if not isinstance(namespace, str) or not namespace.strip():
        return False
    if source.get("status") != "accepted" or source.get("needs_decompose") or kind not in TASK_KINDS:
        return False
    workflow = spec_workflow(kind)
    pattern = re.compile(rf"specs/(\d{{4}})-(\d\d)/\1\2\d\d-{slug}/spec\.md")
    [path] = [name for name in after.files if pattern.fullmatch(name)]
    date.fromisoformat(path.split("/")[2][:8])
    if path in before.files or any(
        name.startswith(path.removesuffix("spec.md") + "decisions/") for name in before.files
    ):
        return False
    origin = source["id"]
    accepted = _approval(before, directory, PROPOSAL_WORKFLOW)
    if accepted is None:
        return False
    note = accepted.get("note", "").strip()
    expected = f"{origin}: {note}" if note else origin
    for tree in (after, final) if final.revision != after.revision else (after,):
        if tree is not after and [name for name in tree.files if pattern.fullmatch(name)] != [path]:
            return False
        target = tree.metadata(path)
        if (
            target.get("id") != f"SPEC-{slug}"
            or target.get("workflow") != workflow
            or target.get("task_kind", kind) != kind
            or target.get("namespace", "global") != namespace
        ):
            return False
        carried = _approval(tree, path.rsplit("/", 1)[0], workflow)
        if (
            not carried
            or carried["by"] != accepted["by"]
            or carried["stage"] != accepted["stage"]
            or carried.get("note") != expected
        ):
            return False
    return True


def verified_removal(snapshot: Snapshot, anchor: str) -> bool:
    match = PROPOSAL.fullmatch(anchor)
    if not match or (snapshot.mode == "staged" and anchor not in snapshot.deleted):
        return False
    proposal, slug = match.groups()
    try:
        before, after, declarations = _deletion(snapshot, anchor)
        source = before.metadata(anchor)
        if source.get("id") != proposal or source.get("workflow") != PROPOSAL_WORKFLOW:
            return False
        directory = anchor.rsplit("/", 1)[0]
        if any(name == directory or name.startswith(directory + "/") for name in after.files):
            return False
        if snapshot.mode == "ci" and any(
            path == directory or path.startswith(directory + "/") for path, _, _ in snapshot.files
        ):
            return False
        # A layout move retains exactly the same formal owner in the deletion commit and final snapshot.
        other = previous_path(anchor) if previous_path(anchor) != anchor else grouped_path(anchor)
        if other in after.files:
            if other in before.files:
                return False
            for tree in (after, Tree(snapshot.root, snapshot.tree)):
                moved = tree.metadata(other)
                if moved.get("id") != proposal or moved.get("workflow") != PROPOSAL_WORKFLOW:
                    return False
            return True
        matches = [parts for value in declarations if len(parts := value.split()) >= 2 and parts[1] == proposal]
        if not matches:
            return _handoff(before, after, source, slug, Tree(snapshot.root, snapshot.tree), directory)
        [declaration] = matches
        return retirement_matches(before, after, source, declaration, directory)
    except (GitError, FrontmatterError, ValueError, yaml.YAMLError):
        # Missing, ambiguous or unreadable evidence never releases an anchor.
        return False
