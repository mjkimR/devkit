"""Read a workspace and its original proposal without changing either tree."""

from __future__ import annotations

from collections.abc import Collection
from pathlib import Path

from devkit_core.core import is_safe_relpath, run_git
from devkit_core.core.git import run_git_result
from devkit_dist.base.docs_layout import previous_path

from devkit_docs.base.layout import PROPOSAL_FILE, PROPOSALS
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.models.namespace import GLOBAL


def companions(root: Path, path: str, files: Collection[str] | None) -> list[str]:
    """Sibling files and reserved records in the supplied snapshot or checkout."""
    parent = path.rpartition("/")[0]
    if files is not None:
        return [name.removeprefix(parent + "/") for name in files if name.startswith(parent + "/")]
    bundle = root / parent
    names = [entry.name for entry in bundle.iterdir()]
    for directory in ("decisions", "envelopes"):
        folder = bundle / directory
        if folder.is_dir() and not folder.is_symlink():
            names.extend(f"{directory}/{entry.name}" for entry in folder.iterdir())
    return names


def evidence_file(bundle: Path, relative: str) -> Path | None:
    """Only regular files beneath the workspace, with no symlink in the path."""
    if not is_safe_relpath(relative, canonical=True):
        return None
    path = bundle / relative
    if path.resolve(strict=True) != path or not path.is_file():
        return None
    with path.open("rb") as stream:
        if not stream.read(1):
            return None
    return path


def proposal_paths(spec: Document) -> list[str]:
    """The former ID has a fixed slug, either global or under the original namespace."""
    bundle = f"{PROPOSALS}/PROP-{spec.id.removeprefix('SPEC-')}"
    paths = [bundle]
    namespace = spec.frontmatter.get("namespace", GLOBAL)
    if namespace != GLOBAL:
        paths.append(f"docs/packages/{namespace}/{bundle.removeprefix('docs/')}")
    return paths


def has_adaptive_pickup(root: Path, spec: Document) -> bool:
    """An unmarked spec cannot discard its transferred request by dropping the header or sidecar."""
    path = spec.path.rpartition("/")[0] + "/pickup.yaml"
    pickup = root / path
    if pickup.is_symlink() or pickup.exists():
        return True
    if not (root / ".git").exists():
        return False
    head = run_git_result(root, "rev-parse", "--verify", "--quiet", "HEAD", ok_returncodes=(0, 1))
    return head.returncode == 0 and bool(
        run_git(root, "--no-lazy-fetch", "log", "-1", "--format=%H", "HEAD", "--", path)
    )


def standalone(root: Path, spec: Document) -> bool:
    """A lost sidecar cannot turn a transferred request into immediate work."""
    if spec.provenance:
        return False
    if not (root / ".git").exists():
        return True
    if run_git(root, "rev-parse", "--is-shallow-repository").strip() != b"false":
        return False
    pickup = spec.path.rpartition("/")[0] + "/pickup.yaml"
    proposal = f"proposals/PROP-{spec.id.removeprefix('SPEC-')}/{PROPOSAL_FILE}"
    history = ("--no-lazy-fetch", "log", "-1", "--format=%H", "HEAD", "--")
    return not run_git(
        root,
        *history,
        pickup,
        f"docs/{proposal}",
        f"docs/packages/*/{proposal}",
        f"docs/work/{proposal}",
        f"docs/packages/*/work/{proposal}",
    )


def retained_proposal(root: Path, spec: Document, source: str) -> tuple[str, str, set[str]] | None:
    """The unique proposal in the retained ancestor tree, including that tree's reserved records."""
    run_git(root, "--no-lazy-fetch", "merge-base", "--is-ancestor", source, "HEAD")
    paths = proposal_paths(spec)
    paths += [previous_path(path) for path in paths]
    listing = run_git(root, "--no-lazy-fetch", "ls-tree", "-rz", "--name-only", source, "--", *paths)
    files = set(listing.decode().split("\0"))
    anchors = [f"{path}/{PROPOSAL_FILE}" for path in paths if f"{path}/{PROPOSAL_FILE}" in files]
    if len(anchors) != 1:
        return None
    path = anchors[0]
    return path, run_git(root, "--no-lazy-fetch", "show", f"{source}:{path}").decode(), files
