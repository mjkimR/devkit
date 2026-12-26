"""Formal-document lifecycle harness shared by the spec and adaptive-dev scenario suites.

The scenarios drive a consumer workspace through the real ``devkit`` CLI in subprocesses, compare Git snapshots and
source bytes, and execute author procedures; they do not claim autonomous semantic judgment. A workspace is built
once per session as a template (Git init plus the setup CLI calls) and each test works on its own copy: no synced
file stores the absolute workspace path, so a copy behaves like a fresh setup.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from devkit_dist.base.docs_layout import GROUPED
from distsupport.guidance import assert_rule

SDD = "sdd"
ADAPTIVE = "adaptive-dev"
ROLES = [("designs", "DESIGN", "design"), ("domain", "DOMAIN", "domain"), ("operations", "OPS", "operations")]
ROLES_INDEXED = ("design", "domain", "operations")  # the reconcile record's formal_docs roles
AREA = "core"
AREA_DIRECTORIES = ("designs", "domain")
DESIGN_ANCHOR = "design.md"
HISTORY = "specs/2026-10/20261001-history/spec.md"
HISTORY_TEXT = '---\nid: SPEC-history\nsummary: "Retained historical delivery."\nstatus: completed\n---\n# Retained historical bytes\n'


def home(root: str, directory: str, identifier: str, area: str = AREA) -> str:
    """The ID-named directory that moves with its document: a DESIGN bundle, or a DOMAIN/OPS support parent."""
    scope = f"/{area}" if directory in AREA_DIRECTORIES else ""
    return f"{root}/{GROUPED[directory]}{scope}/{identifier}"


def canonical(root: str, directory: str, identifier: str, area: str = AREA) -> str:
    owned = home(root, directory, identifier, area)
    return f"{owned}/{DESIGN_ANCHOR}" if directory == "designs" else f"{owned}.md"


def support(root: str, directory: str, identifier: str, name: str, area: str = AREA) -> str:
    owned = home(root, directory, identifier, area)
    return f"{owned}/{name}" if directory == "designs" else f"{owned}/artifacts/{name}"


def is_support(path: str) -> bool:
    """Parent-owned support: any non-anchor file in a DESIGN bundle, or a file under a DOMAIN/OPS artifacts directory."""
    bundled = re.search(r"/designs/[^/]+/DESIGN-[^/]+/(.+)$", path)
    return "/artifacts/" in path or (bundled is not None and bundled.group(1) != DESIGN_ANCHOR)


def is_canonical(path: str) -> bool:
    return path.endswith(".md") and not is_support(path) and not path.endswith("/README.md")


UNRELATED = canonical("docs", "domain", "DOMAIN-unrelated")
ROUTER = canonical("docs", "designs", "DESIGN-router")


class Exercise:
    """A consumer workspace at ``root`` driven through the real CLI under the given development approach."""

    def __init__(self, root: Path, approach: str) -> None:
        self.root = root
        self.approach = approach
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("DEVKIT_", "PYTHONPATH"))}
        self.history = root / HISTORY
        self.history_bytes = HISTORY_TEXT.encode()
        self.initial_history: dict[str, bytes] = {}

    def run(self, *args: str, expected: int = 0, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(args, cwd=cwd or self.root, env=self.env, text=True, capture_output=True, check=False)
        assert result.returncode == expected, result.stdout + result.stderr
        return result

    def cli(self, *args: str, expected: int = 0) -> subprocess.CompletedProcess[str]:
        return self.run(sys.executable, "-m", "devkit_dist", *args, "-w", str(self.root), expected=expected)

    def json(self, *args: str) -> dict:
        return json.loads(self.cli(*args, "--format", "json").stdout)

    def init_git(self, branch: str, name: str) -> None:
        self.run("git", "init", "-q", "-b", branch, str(self.root), cwd=self.root.parent)
        self.run("git", "config", "user.name", name)
        self.run("git", "config", "user.email", "synthetic@example.invalid")

    def write(self, path: str, text: str) -> Path:
        result = self.root / path
        result.parent.mkdir(parents=True, exist_ok=True)
        result.write_text(text)
        return result

    def snapshot(self, directory: str) -> dict[str, bytes]:
        return {
            p.relative_to(self.root).as_posix(): p.read_bytes()
            for p in (self.root / directory).rglob("*")
            if p.is_file()
        }

    def relative(self, origin: str, target: str) -> str:
        return os.path.relpath(self.root / target, (self.root / origin).parent)

    def doc(self, path: str, identifier: str, body: str, extra: str = "", status: str = "active") -> Path:
        """Write a formal document; a document in an area directory carries that directory as its ``area``."""
        scoped = re.search(r"(?:^|/)(?:designs|domain)/([^/]+)/", path)
        area = f"area: {scoped.group(1)}\n" if scoped else ""
        return self.write(
            path,
            f'---\nid: {identifier}\ntitle: Retained subject\nsummary: "Retained subject and its source-specific support."\nstatus: {status}\n{area}{extra}---\n# [{identifier}] Retained subject\n\n{body}\n',
        )

    def relocate(self, directory: str, source: str, target: str) -> None:
        """Move a document's home: a DESIGN bundle whole, or a DOMAIN/OPS file with its support directory."""
        (self.root / target).parent.mkdir(parents=True, exist_ok=True)
        if directory != "designs":
            (self.root / f"{source}.md").rename(self.root / f"{target}.md")
        (self.root / source).rename(self.root / target)

    def archive(self, root: str, directory: str, identifier: str, area: str = AREA) -> str:
        """Move a retiring document's home into ``<root>/_archive/`` and return its archived canonical path.

        A DESIGN bundle moves whole; a DOMAIN/OPS file moves with its support directory when one remains.
        """
        source = home(root, directory, identifier, area)
        target = home(f"{root}/_archive", directory, identifier, area)
        moved = canonical(f"{root}/_archive", directory, identifier, area)
        assert not (self.root / target).exists() and not (self.root / moved).exists(), target
        (self.root / target).parent.mkdir(parents=True, exist_ok=True)
        if directory != "designs":
            (self.root / f"{source}.md").rename(self.root / moved)
        if (self.root / source).exists():
            (self.root / source).rename(self.root / target)
        self.prune(self.root / source)
        assert not (self.root / canonical(root, directory, identifier, area)).exists()
        return moved

    def prune(self, path: Path) -> None:
        """Remove the empty directories left above ``path`` inside ``docs``."""
        for directory in path.parents:
            if directory == self.root / "docs" or not directory.exists() or any(directory.iterdir()):
                break
            directory.rmdir()

    def orphaned(self, output: str, owned: str) -> None:
        """The rule output reports a file inside the parentless home ``owned``."""
        assert any(path.startswith(f"{owned}/") for path in re.findall(r"file=(\S+)", output)), output

    def rules(self, expected: int = 0, staged: bool = False) -> str:
        return self.cli("rules", "check", *(["--staged"] if staged else ["docs"]), expected=expected).stdout

    def resolve(self, identifier: str) -> dict:
        return self.json("docs", "resolve", identifier)["documents"][0]

    def links(self, path: str) -> None:
        for target in re.findall(r"\]\(([^)]+)\)", (self.root / path).read_text()):
            assert ((self.root / path).parent / target).resolve().exists(), (path, target)

    def commit(self, message: str) -> str:
        self.run("git", "add", "docs", "src", ".devkit/config.toml", ".devkit/installation.json", "specs", "packages")
        self.run("git", "commit", "-qm", message)
        return self.run("git", "rev-parse", "HEAD").stdout.strip()

    def reconcile_snapshot(self, require_removed: bool = False) -> None:
        """The native rule checks each declared modified target's diff evidence and rejects one without a staged change."""
        self.run("git", "add", "docs", "src")
        targets = self.run("git", "diff", "--cached", "--name-only", "--no-renames", "--", "docs").stdout.splitlines()
        removed = self.run(
            "git", "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=D", "--", "docs"
        ).stdout.splitlines()
        assert targets and any(is_support(path) for path in targets)
        maintained_path = next(path for path in targets if is_canonical(path))
        if require_removed:
            assert removed and any(is_support(path) for path in removed)
        bundle = "specs/2026-11/20261116-maintenance"
        self.write(
            f"{bundle}/spec.md",
            '---\nid: SPEC-maintenance\nsummary: "Maintain formal statements and support."\nstatus: completed\n---\n# Maintenance\n\n## Acceptance Criteria\n\n### [AC-01] Maintained subject\n- Given a retained subject\n- When maintained\n- Then its actual links and owners agree\n',
        )
        self.write(
            f"{bundle}/tasks.md",
            "---\nid: TASKS-maintenance\nspec: SPEC-maintenance\n---\n- [x] **Task 1**: retained maintenance\n  - **_Boundary**: `src/`\n  - _Requirements: AC-01_\n",
        )
        record = f"{bundle}/reconcile.md"
        # The newly resolved record indexes its formal assessment: the maintained ID under its role, a reason elsewhere.
        stem = Path(maintained_path).stem
        maintained = Path(maintained_path).parent.name if stem == "design" else stem
        fields = {"DESIGN-": "design", "DOMAIN-": "domain", "OPS-": "operations"}
        role = next(name for prefix, name in fields.items() if maintained.startswith(prefix))
        plural = {"design": "related_designs", "domain": "related_domains", "operations": "related_operations"}
        coverage = f"{plural[role]}: [{maintained}]\nformal_docs:\n" + "".join(
            f'  {other}: "none: the maintenance changes no {other} statement"\n' for other in plural if other != role
        )

        def write_record(paths: list[str]) -> None:
            self.write(
                record,
                "---\nreconcile_id: REC-maintenance\nstatus: resolved\ntargets:\n"
                + "".join(f"  - file: {path}\n    resolution: modified\n" for path in paths)
                + coverage
                + "---\n# Source-identified maintenance\nCanonical and support paths compared against actual source and staged changes.\n",
            )
            self.run("git", "add", bundle)

        write_record([*targets, UNRELATED])
        negative = self.rules(expected=1, staged=True)
        assert "RULE-reconcile-contract" in negative and "DOMAIN-unrelated.md" in negative
        write_record(targets)
        self.rules(staged=True)
        assert all(f"file: {path}\n" in (self.root / record).read_text() for path in removed)

    def finish(self, identifier: str, source: str) -> None:
        self.rules()
        assert self.history.read_bytes() == self.history_bytes
        assert self.json("config", "show")["configuration"]["development"]["approach"] == self.approach
        if self.approach == ADAPTIVE:
            assert self.snapshot("specs") == self.initial_history
            assert not list(self.root.glob("**/envelopes/*.yaml"))
            assert not list((self.root / ".devkit").glob("workflow-record*"))
            self.write(
                ".devkit/adaptive-dev.md",
                f"# Current facts\nDocuments: {identifier}; missing required operational source: undocumented.\nSource identity: {source}; check: actual CLI observations in fixture.\n",
            )


def build_template(tmp_path_factory: pytest.TempPathFactory, name: str, setup: Callable[[Path], object]) -> Path:
    """Run ``setup`` once on a fresh workspace and return it; tests copy it with ``clone`` and never write into it."""
    root = tmp_path_factory.mktemp(name) / "workspace"
    root.mkdir()
    setup(root)
    return root


def clone(template: Path, root: Path) -> Path:
    """Copy a template workspace, Git metadata included, to ``root``."""
    shutil.copytree(template, root, symlinks=True)
    return root


def assert_formal_guidance(writing: str) -> None:
    assert_rule(writing, "reclassification")
    assert_rule(writing, "source provenance")


def initialize(root: Path, approach: str) -> Exercise:
    """The formal lifecycle setup: Git, configuration, retained history, sync and the installed writing guidance."""
    e = Exercise(root, approach)
    e.init_git("exercise", "Synthetic lifecycle exercise")
    e.write(
        ".devkit/config.toml",
        f'[development]\napproach="{approach}"\n[presets]\ndocs="core"\ndevelopment="core"\n[[tool.docs.namespaces]]\nname="api"\npath="packages/api"\n',
    )
    e.write("packages/api/.keep", "registered package\n")
    e.write("src/mechanism.py", "MODE = 1\n")
    e.write("src/other.py", "LIVE = True\n")
    e.write(HISTORY, HISTORY_TEXT)
    e.write(
        "specs/2026-10/20261001-history/reconcile.md",
        "---\nreconcile_id: REC-history\nstatus: resolved\ntargets: []\nformal_docs:\n"
        + "".join(f'  {role}: "none: the historical delivery predates {role} documents"\n' for role in ROLES_INDEXED)
        + "---\n# Retained reconciliation\n",
    )
    e.cli("sync")
    context = e.json("get-context", "docs")
    assert {p["path"].split("/")[-1] for p in context["instructions"]} >= {
        "design-writing.md",
        "domain-writing.md",
        "operations-writing.md",
    }
    # Each approach's suite asserts its own installed guide; this shared harness checks only the docs-owned steps.
    writing = (root / ".devkit/managed/docs/instructions/living-spec-writing.md").read_text()
    assert_formal_guidance(writing)
    return e


def formal_template(tmp_path_factory: pytest.TempPathFactory, approach: str) -> Path:
    """The formal lifecycle workspace for ``approach``, built once."""
    return build_template(tmp_path_factory, f"formal-{approach}", lambda root: initialize(root, approach))


def formal_exercise(template: Path, root: Path, approach: str) -> Exercise:
    """A copy of a ``formal_template`` at ``root`` with its retained history recorded."""
    e = Exercise(clone(template, root), approach)
    assert e.history.read_bytes() == e.history_bytes
    e.initial_history = e.snapshot("specs")
    return e


def _derive_entrypoints(e: Exercise, parent: str, identifier: str) -> None:
    """SDD uses actual existing derive/select/apply: applied once, then a no-op that keeps the bytes."""
    bundle = "specs/2026-11/20261116-mechanism"
    e.write(
        f"{bundle}/spec.md",
        '---\nid: SPEC-mechanism\nsummary: "Maintain retained mechanism anchors."\nstatus: in-progress\n---\n# Mechanism\n\n## Acceptance Criteria\n\n### [AC-01] Retained source\n- Given source\n- When read\n- Then anchors identify it\n',
    )
    e.write(
        f"{bundle}/tasks.md",
        "---\nid: TASKS-mechanism\nspec: SPEC-mechanism\n---\n- [x] **Task 1**: mechanism\n  - **_Boundary**: `src/`\n  - _Requirements: AC-01_\n",
    )
    e.write(
        f"{bundle}/reconcile.md",
        f"---\nreconcile_id: REC-mechanism\nstatus: pending\ntargets:\n  - file: {parent}\n    resolution: modified\n---\n",
    )
    before_body = (e.root / parent).read_text().split("---\n", 2)[2]
    args = (
        "spec",
        "entrypoints",
        "derive",
        "--spec",
        bundle,
        "--apply",
        "--target",
        identifier,
        "--code",
        "src/mechanism.py",
        "--code",
        "src/other.py",
    )
    assert "applied=1" in e.cli(*args).stdout
    assert (e.root / parent).read_text().split("---\n", 2)[2] == before_body
    before = (e.root / parent).read_bytes()
    assert "applied=0" in e.cli(*args).stdout and (e.root / parent).read_bytes() == before


def composed_formal_maintenance(e: Exercise, docs_root: str, directory: str, prefix: str, kind: str) -> None:
    """Create, rename, move, split, transfer and retire one formal subject with its support, checking each step."""
    identifier = f"{prefix}-original"
    owned = home(docs_root, directory, identifier)
    parent = canonical(docs_root, directory, identifier)
    detail = canonical(docs_root, directory, f"{prefix}-detail")
    artifact = support(docs_root, directory, identifier, "example.md")
    data = support(docs_root, directory, identifier, "data.csv")
    router = ROUTER
    related = f"related_{ {'DESIGN': 'designs', 'DOMAIN': 'domains', 'OPS': 'operations'}[prefix] }: [{identifier}]\n"
    unaffected = e.doc(UNRELATED, "DOMAIN-unrelated", "Unrelated conceptual meaning.\n").read_bytes()
    csv = "size,latency\n4,12\n"
    e.write(data, csv)
    e.write(artifact, f"# Example\nParent `{identifier}`. [data](data.csv).\n")
    source_hash = hashlib.sha256((e.root / "src/mechanism.py").read_bytes()).hexdigest()

    def body(owner_path: str, data_path: str, revision: str) -> str:
        return f"Source identity: {revision}. [source]({e.relative(owner_path, 'src/mechanism.py')}).\n[data]({e.relative(owner_path, data_path)}). Independent detail `{prefix}-detail`."

    e.doc(parent, identifier, body(parent, data, source_hash))
    e.doc(detail, f"{prefix}-detail", f"Independent maintained detail for `{identifier}`.")
    e.doc(router, "DESIGN-router", f"Owner `{identifier}`. [data]({e.relative(router, data)}).", related)
    e.rules()
    assert e.resolve(identifier)["path"] == parent
    assert identifier in str(e.json("docs", "search", identifier, "--mode", "lexical"))
    assert "DESIGN-router" in str(e.json("docs", "refs", identifier, "--direction", "in"))
    assert len(e.json("docs", "list", kind, "--namespace", "api")["documents"]) >= 1
    e.commit("create formal subject and support")
    original_bytes = (e.root / parent).read_bytes()
    (e.root / parent).unlink()
    e.run("git", "add", parent)
    # Without its canonical document the support has no parent: an anchor-less bundle, or an orphan artifacts directory.
    e.orphaned(e.rules(expected=1, staged=True), owned)
    (e.root / parent).write_bytes(original_bytes)
    e.run("git", "add", parent)
    # Update source and compare the precise retained bytes, without changing unrelated roles.
    e.write("src/mechanism.py", "MODE = 2\n")
    source_hash = hashlib.sha256((e.root / "src/mechanism.py").read_bytes()).hexdigest()
    e.doc(parent, identifier, body(parent, data, source_hash))
    # Same-kind rename carries parent-owned support; aliases preserve identity, not filesystem paths.
    renamed = f"{prefix}-renamed"
    new_home = home(docs_root, directory, renamed)
    new_parent = canonical(docs_root, directory, renamed)
    e.relocate(directory, owned, new_home)
    data = support(docs_root, directory, renamed, "data.csv")
    artifact = support(docs_root, directory, renamed, "example.md")
    e.doc(new_parent, renamed, body(new_parent, data, source_hash), f"aliases: [{identifier}]\n")
    e.write(
        artifact,
        f"# Example\nParent `{renamed}`. [data](data.csv).\n[source]({e.relative(artifact, 'src/mechanism.py')}).\n",
    )
    e.doc(router, "DESIGN-router", f"Owner `{identifier}`. [data]({e.relative(router, data)}).", related)
    e.cli("rules", "fix", "docs")
    assert e.resolve(identifier)["id"] == renamed
    assert not (e.root / parent).exists() and not (e.root / owned).exists()
    # Support left at the old ID is parentless; the old-ID alias never legalizes it.
    orphan = e.write(support(docs_root, directory, identifier, "orphan.csv"), csv)
    e.orphaned(e.rules(expected=1), owned)
    orphan.unlink()
    e.prune(orphan)
    # Move unchanged identity between global and registered roots in both directions, changing area on the way out.
    original_root = docs_root
    area = AREA
    for destination, destination_area in [
        ("docs/packages/api" if docs_root == "docs" else "docs", "moved"),
        (original_root, AREA),
    ]:
        moved_home = home(destination, directory, renamed, destination_area)
        e.relocate(directory, new_home, moved_home)
        e.prune(e.root / new_home)
        assert not (e.root / new_parent).exists()
        docs_root, area, new_home = destination, destination_area, moved_home
        new_parent = canonical(docs_root, directory, renamed, area)
        data = support(docs_root, directory, renamed, "data.csv", area)
        artifact = support(docs_root, directory, renamed, "example.md", area)
        e.doc(new_parent, renamed, body(new_parent, data, source_hash), f"aliases: [{identifier}]\n")
        e.write(
            artifact,
            f"# Example\nParent `{renamed}`. [data](data.csv).\n[source]({e.relative(artifact, 'src/mechanism.py')}).\n",
        )
        e.doc(router, "DESIGN-router", f"Owner `{renamed}`. [data]({e.relative(router, data)}).")
        assert e.resolve(identifier)["path"] == new_parent
        for linked in [new_parent, artifact, router]:
            e.links(linked)
        assert (e.root / data).read_text() == csv
        e.rules()
    # A split gives retained CSV one new canonical parent and keeps independent detail identity.
    split = f"{prefix}-split"
    split_path = canonical(docs_root, directory, split)
    split_data = support(docs_root, directory, split, "data.csv")
    e.doc(split_path, split, "Owns the measured support subject.")
    (e.root / split_data).parent.mkdir(parents=True, exist_ok=True)
    (e.root / data).rename(e.root / split_data)
    e.doc(new_parent, renamed, body(new_parent, split_data, source_hash), f"aliases: [{identifier}]\n")
    e.write(artifact, f"# Example\nParent `{renamed}`. [data]({e.relative(artifact, split_data)}).\n")
    e.doc(router, "DESIGN-router", f"Owner `{renamed}`. [data]({e.relative(router, split_data)}).")
    assert not (e.root / data).exists() and e.resolve(f"{prefix}-detail")["path"] == detail
    # Cross-kind transfer retires the previous node, never gives the receiving prefix an old-prefix alias.
    receiving_dir, receiving_prefix, _ = ROLES[(next(i for i, row in enumerate(ROLES) if row[1] == prefix) + 1) % 3]
    receiving = f"{receiving_prefix}-transferred"
    receiving_path = canonical(docs_root, receiving_dir, receiving)
    receiving_data = support(docs_root, receiving_dir, receiving, "data.csv")
    e.doc(receiving_path, receiving, "Owns the transferred support subject.")
    (e.root / receiving_data).parent.mkdir(parents=True, exist_ok=True)
    (e.root / split_data).rename(e.root / receiving_data)
    e.prune(e.root / split_data)
    # Retirement moves the retired node into its docs root's archive in the same change.
    split_path = e.archive(docs_root, directory, split)
    e.doc(split_path, split, f"Receiving owner `{receiving}`.", status="retired")
    e.doc(new_parent, renamed, body(new_parent, receiving_data, source_hash), f"aliases: [{identifier}]\n")
    e.write(artifact, f"# Example\nParent `{renamed}`. [data]({e.relative(artifact, receiving_data)}).\n")
    e.doc(router, "DESIGN-router", f"Owner `{renamed}`. [data]({e.relative(router, receiving_data)}).")
    e.doc(receiving_path, receiving, "Transferred support.", f"aliases: [{split}]\n")
    e.rules(expected=1)
    e.doc(receiving_path, receiving, "Owns the transferred support subject.")
    assert len(list((e.root / "docs").rglob("data.csv"))) == 1
    assert (e.root / receiving_data).read_text() == csv
    e.rules()
    # SDD uses actual existing derive/select/apply. Adaptive authors optional anchors without inventing SDD input.
    extra = f"aliases: [{identifier}]\n"
    if prefix == "DESIGN":
        if e.approach == SDD:
            _derive_entrypoints(e, new_parent, identifier)
        extra += "entrypoints: [src/mechanism.py, src/other.py]\n"
        e.doc(new_parent, renamed, body(new_parent, receiving_data, source_hash), extra)
    if e.approach == SDD:
        e.reconcile_snapshot(require_removed=True)
    retained = e.commit("retain updated source and composed maintenance")
    # Retirement and real source-deletion snapshot; obsolete live declarations cannot be waived by status.
    (e.root / "src/mechanism.py").unlink()
    # The retired document and its support move into the archive; their relative links are repaired there.
    new_parent = e.archive(docs_root, directory, renamed, area)
    artifact = support(f"{docs_root}/_archive", directory, renamed, "example.md", area)
    history_body = f"Historical source src/mechanism.py at commit {retained}. [data]({e.relative(new_parent, receiving_data)}). Useful source src/other.py."
    e.doc(new_parent, renamed, history_body, extra, status="retired")
    e.write(
        artifact,
        f"# Example\nParent `{renamed}`. [data]({e.relative(artifact, receiving_data)}).\nHistorical source src/mechanism.py at commit {retained}. [live]({e.relative(artifact, 'src/other.py')}).\n",
    )
    e.run("git", "add", "docs", "src")
    if prefix == "DESIGN":
        assert "Dead code entrypoint" in e.rules(expected=1, staged=True)
        extra = f"aliases: [{identifier}]\nentrypoints: [src/other.py]\n"
        e.doc(new_parent, renamed, history_body, extra, status="retired")
        e.run("git", "add", new_parent)
    if e.approach == SDD:
        e.reconcile_snapshot()
    e.rules(staged=True)
    listed = e.json("docs", "list", kind, "--all-namespaces")["documents"]
    assert renamed not in {d["id"] for d in listed}
    assert renamed in {d["id"] for d in e.json("docs", "list", kind, "--history", "--all-namespaces")["documents"]}
    assert e.resolve(identifier)["status"] == "retired"
    assert "DESIGN-router" in str(e.json("docs", "refs", renamed, "--direction", "in"))
    for linked in [new_parent, artifact, router]:
        e.links(linked)
    assert (e.root / UNRELATED).read_bytes() == unaffected
    e.finish(renamed, source_hash)
