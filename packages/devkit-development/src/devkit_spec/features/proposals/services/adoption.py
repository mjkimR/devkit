"""Validate and convert a committed queue bundle in a provisional checkout."""

from __future__ import annotations

from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from devkit_agt.features.rules.models.markdown import extract_links
from devkit_core.core import FrontmatterError, GitError, atomic_write_text, is_safe_relpath, run_git, run_git_text
from devkit_core.core.frontmatter import parse, set_field
from devkit_core.core.git import run_git_result
from devkit_dist.base.docs_layout import grouped_path, previous_path
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.services.workspace import classify_workspace, neutral_sections

from devkit_spec.base.axes import DEFAULT_EFFORT, PROPOSAL_WORKFLOW
from devkit_spec.base.errors import ProposalInvalidError


def require_formal(root: Path, anchor: Path) -> None:
    """Keep neutral and contradictory anchors out of ordinary SDD mutations."""
    path = anchor.relative_to(root).as_posix()
    owner = classify_workspace(root, path)
    if owner.kind != "formal":
        raise ProposalInvalidError(
            f"{path}: expected a formal proposal, {owner.problem or 'queued request requires explicit adoption'}",
            target_files=[path],
            fix="Check ownership against the published request. Use proposal new --from-queue only for a neutral source",
        )
    if (root / ".git").exists():
        try:
            matches = []
            for candidate in sorted({path, previous_path(path)}):
                blob = run_git_result(
                    root, "--no-lazy-fetch", "rev-parse", "-q", "--verify", f"HEAD:{candidate}", ok_returncodes=(0, 1)
                )
                if blob.returncode == 0:
                    matches.append((candidate, blob.stdout.decode().strip()))
            if not matches:
                return  # A new proposal may have no committed predecessor.
            [(prior_path, oid)] = matches
            committed = run_git(root, "--no-lazy-fetch", "cat-file", "blob", oid).decode()
        except (GitError, ValueError) as exc:
            raise ProposalInvalidError(f"{path}: cannot verify committed ownership", target_files=[path]) from exc
        prior = classify_workspace(root, grouped_path(prior_path), text=committed, files=())
        if prior.kind != "formal":
            raise ProposalInvalidError(
                f"{path}: the committed source has no verified formal ownership",
                target_files=[path],
                fix="Verify the published source and complete guarded adoption before formal changes",
            )


def _inventory(root: Path, bundle: Path, source: str, *, evidence: bytes | None = None) -> dict[str, str]:
    """Check both staged and working files, including ignored material and symlinks."""
    folder = bundle.relative_to(root).as_posix()
    listing = run_git(root, "--no-lazy-fetch", "ls-tree", "-rz", "--name-only", source, "--", folder)
    tracked = set(listing.decode().split("\0")) - {""}
    if not tracked or run_git(root, "--no-lazy-fetch", "diff", "--cached", "--name-only", source, "--", folder):
        raise ProposalInvalidError(f"{folder} must match the committed queue source", target_files=[folder])
    paths = {}
    for entry in sorted(bundle.rglob("*")):
        name = entry.relative_to(root).as_posix()
        if entry.is_symlink() or not is_safe_relpath(name, canonical=True):
            raise ProposalInvalidError(f"{name}: unsafe source path", target_files=[name])
        if evidence is not None and entry == bundle / "materials/pickup.yaml" and entry.read_bytes() == evidence:
            continue
        if entry.is_dir():
            continue
        if (
            not entry.is_file()
            or name not in tracked
            or entry.read_bytes() != run_git(root, "--no-lazy-fetch", "show", f"{source}:{name}")
        ):
            raise ProposalInvalidError(f"{name} differs from the committed queue source", target_files=[name])
        tracked.remove(name)
        relative = entry.relative_to(bundle).as_posix()
        paths[relative] = relative
    if tracked:
        raise ProposalInvalidError(f"{folder} is missing committed files", target_files=sorted(tracked))
    return paths


def _history(root: Path, source: str, path: str) -> str:
    """Reject stripped formal bindings. A project's original commit survives relocation and cloning."""
    if run_git_text(root, "rev-parse", "--is-shallow-repository") != "false":
        raise ProposalInvalidError("Queue adoption requires the source history", target_files=[path])
    paths = sorted({path, previous_path(path)})
    changes = run_git_text(root, "--no-lazy-fetch", "log", "--format=%H", source, "--", *paths)
    for revision in changes.splitlines()[1:]:
        names = run_git(root, "--no-lazy-fetch", "ls-tree", "-rz", "--name-only", revision, "--", *paths)
        prior = names.decode().rstrip("\0").split("\0")
        if len(prior) != 1 or not prior[0]:
            raise ProposalInvalidError(f"{path} has ambiguous history at {revision}", target_files=paths)
        text = run_git(root, "--no-lazy-fetch", "show", f"{revision}:{prior[0]}").decode()
        if classify_workspace(root, grouped_path(prior[0]), text=text, files=()).kind != "neutral":
            raise ProposalInvalidError(f"{path} has conflicting prior ownership at {revision}", target_files=[path])
    return run_git_text(root, "--no-lazy-fetch", "rev-list", "--first-parent", "--max-parents=0", source)


@dataclass
class Adoption:
    """A validated in-place transition, still subject to workflow checks and Host publication."""

    text: str
    draft: dict[str, Any]
    record: dict[str, Any]

    def _check_source(self, root: Path, anchor: Path, evidence: bytes | None = None) -> None:
        source = self.record["source"]
        path = anchor.relative_to(root).as_posix()
        try:
            if evidence is not None:
                _inventory(root, anchor.parent, source, evidence=evidence)
            if (
                anchor.resolve() == anchor
                and not (anchor.parent / "materials").is_symlink()
                and run_git_text(root, "rev-parse", "HEAD") == source
                and anchor.read_bytes() == self.text.encode()
                and (evidence is None or (anchor.parent / "materials/pickup.yaml").read_bytes() == evidence)
            ):
                return
        except (GitError, OSError, UnicodeError, ProposalInvalidError):
            pass
        raise ProposalInvalidError(
            f"{path}: queue source changed during adoption",
            target_files=[path],
            fix="Reread the queue bundle and reconsider adoption against the current source",
        )

    def apply(self, root: Path, anchor: Path) -> None:
        """Record evidence first, then replace the anchor atomically. Never overwrite existing evidence."""
        # Use the shared field editor so comments, line endings and the request body stay intact.
        updated = set_field(self.text, "approach", PROPOSAL_WORKFLOW, keep_comment=False)
        updated = updated.replace(f"\napproach: {PROPOSAL_WORKFLOW}", f"\nworkflow: {PROPOSAL_WORKFLOW}", 1)
        for field in ("status", "task_kind", "planning_effort", "dev_effort"):
            updated = set_field(updated, field, self.draft[field])
        if parse(updated).data != self.draft:
            raise ProposalInvalidError("Cannot safely update the queued frontmatter", target_files=[anchor.name])
        evidence = yaml.safe_dump(self.record, allow_unicode=True, sort_keys=False)
        pickup = anchor.parent / "materials/pickup.yaml"
        self._check_source(root, anchor)
        created = not pickup.parent.exists()
        pickup.parent.mkdir(exist_ok=True)
        try:
            try:
                handle = pickup.open("x", encoding="utf-8")
            except FileExistsError as exc:
                path = pickup.relative_to(root).as_posix()
                raise ProposalInvalidError(
                    f"{path}: pickup evidence appeared during adoption",
                    target_files=[path],
                    fix="Reread the current proposal and its pickup evidence before continuing",
                ) from exc
            try:
                with handle:
                    handle.write(evidence)
                self._check_source(root, anchor, evidence.encode())
                atomic_write_text(anchor, updated)
            except BaseException:
                with suppress(OSError):
                    if not pickup.is_symlink() and pickup.read_bytes() == evidence.encode():
                        pickup.unlink()
                raise
        except BaseException:
            if created:
                with suppress(OSError):
                    pickup.parent.rmdir()
            raise


def prepare_adoption(root: Path, anchor: Path, index: DocumentIndex, task: dict[str, str], kind: str) -> Adoption:
    path = anchor.relative_to(root).as_posix()
    bundle = anchor.parent
    if anchor.resolve() != anchor or (bundle / "materials/pickup.yaml").exists() or (bundle / "pickup.yaml").exists():
        raise ProposalInvalidError(f"{path}: unsafe source or existing pickup evidence", target_files=[path])
    owner = classify_workspace(root, path, index=index)
    if owner.kind != "neutral":
        raise ProposalInvalidError(f"{path}: {owner.problem or 'expected a queued request'}", target_files=[path])
    try:
        source = run_git_text(root, "--no-lazy-fetch", "rev-parse", "--verify", "HEAD^{commit}")
        paths = _inventory(root, bundle, source)
        project = _history(root, source, path)
        text = run_git(root, "--no-lazy-fetch", "show", f"{source}:{path}").decode()
        parsed = parse(text)
    except (GitError, OSError, UnicodeError, FrontmatterError) as exc:
        raise ProposalInvalidError(f"{path}: cannot verify the committed queue source", target_files=[path]) from exc
    data = parsed.data
    assert data is not None
    for field in ("supersedes", "decomposed_from"):
        if field in data and not isinstance(data[field], str):
            raise ProposalInvalidError(f"{path}: {field} must be a proposal ID", target_files=[path])
    aliases = data.get("aliases", [])
    links = data.get("links", [])
    sections = neutral_sections(text)
    record = {
        "proposal": data["id"],
        "aliases": aliases,
        "source": source,
        "namespace": data.get("namespace", GLOBAL),
        "task": task,
        "project": project,
        "goal": sections["Request"],
        "rationale": sections["Rationale"],
        "links": list(dict.fromkeys([*links, *(link.target for link in extract_links(parsed.body))])),
        "priority": data.get("priority"),
        "milestone": data.get("milestone"),
        "paths": paths,
    }
    del data["approach"]
    data.update(
        status="draft",
        workflow=PROPOSAL_WORKFLOW,
        task_kind=kind,
        planning_effort=DEFAULT_EFFORT,
        dev_effort=DEFAULT_EFFORT,
    )
    return Adoption(text, data, record)
