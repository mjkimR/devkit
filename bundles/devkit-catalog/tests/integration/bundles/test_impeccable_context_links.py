"""Real Git/filesystem contract of the optional context-link shell helper."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest
from devkit_dist.base.docs_layout import GROUPED, check_docs_root
from devkit_dist.base.errors import ConfigError

SCRIPT = (
    Path(__file__).parents[3]
    / "src/devkit_catalog/app_uiux_improve/bundle/skills/app-uiux-improve/scripts/link-impeccable-context.sh"
)
ENTRIES = ("PRODUCT.md", "DESIGN.md", ".impeccable")
PATTERNS = b"/PRODUCT.md\n/DESIGN.md\n/.impeccable\n"
SHELLS = ["sh", *(["dash"] if shutil.which("dash") else [])]


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True, stderr=subprocess.PIPE).strip()


def repository(tmp_path: Path, source_name: str = "docs/reference/materials/impeccable") -> tuple[Path, Path]:
    root = tmp_path / "repo with spaces"
    root.mkdir()
    git(root, "init", "-q")
    # Snapshot assertions include Git metadata; fixture commits must leave no background writer.
    git(root, "config", "maintenance.auto", "false")
    git(root, "config", "gc.auto", "0")
    git(root, "config", "user.name", "Context test")
    git(root, "config", "user.email", "context@example.invalid")
    source = root / source_name
    source.mkdir(parents=True)
    (source / "PRODUCT.md").write_text("Tracked product context.\n")
    (source / "DESIGN.md").write_text("Tracked design context.\n")
    (source / ".impeccable").mkdir()
    (source / ".impeccable/config.json").write_text("{}\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "fixture")
    return root, source


def run(
    root: Path, *args: str, shell: str = "sh", extra_env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, **(extra_env or {})}
    return subprocess.run([shell, str(SCRIPT), *args], cwd=root, env=env, text=True, capture_output=True, timeout=15)


def tree(root: Path) -> dict[str, tuple[int, int, bytes | str]]:
    return {
        path.relative_to(root).as_posix(): (
            path.lstat().st_mode,
            path.lstat().st_mtime_ns,
            os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else b"",
        )
        for path in root.rglob("*")
    }


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#read-only-context-inspection", "CAP-DLV-uiux-improvement#bounded-context-setup"
)
@pytest.mark.parametrize("shell", SHELLS)
def test_links_are_relative_idempotent_and_checked_without_writes(tmp_path: Path, shell: str) -> None:
    root, source = repository(tmp_path)
    before_head = git(root, "rev-parse", "HEAD")
    first = run(root, shell=shell)
    assert first.returncode == 0, first
    assert "code=LINK_CLEAN exit=0" in first.stdout
    for entry in ENTRIES:
        assert (root / entry).is_symlink()
        assert os.readlink(root / entry) == f"docs/reference/materials/impeccable/{entry}"
        assert (root / entry).resolve() == source / entry
        assert f"[CONTEXT_LINK: {entry} code=LINK_CREATED action=NONE]" in first.stdout
    exclude = root / ".git/info/exclude"
    assert exclude.read_bytes().endswith(PATTERNS)
    assert git(root, "check-ignore", "PRODUCT.md", ".impeccable") == "PRODUCT.md\n.impeccable"
    before = tree(root)
    repeated = run(root, shell=shell)
    checked = run(root, "--check", shell=shell)
    assert repeated.returncode == checked.returncode == 0
    assert tree(root) == before
    assert git(root, "rev-parse", "HEAD") == before_head
    assert all("LINK_OK" in line for line in checked.stdout.splitlines() if line.startswith("[CONTEXT_LINK:"))


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#context-link-helper",
    "CAP-DLV-uiux-improvement#read-only-context-inspection",
    "CAP-DLV-uiux-improvement#bounded-context-setup",
)
@pytest.mark.parametrize("shell", SHELLS)
def test_check_reports_every_unresolved_state_and_preserves_root(tmp_path: Path, shell: str) -> None:
    root, source = repository(tmp_path)
    assert run(root).returncode == 0
    (root / "PRODUCT.md").unlink()
    (root / "PRODUCT.md").write_bytes((source / "PRODUCT.md").read_bytes())
    (root / "DESIGN.md").unlink()
    (root / "DESIGN.md").symlink_to("absent")
    (root / ".impeccable").unlink()
    (root / ".impeccable").mkdir()
    (root / ".impeccable/config.json").write_text("different\n")
    before = tree(root)
    checked = run(root, "--check", shell=shell)
    assert checked.returncode == 1
    assert "PRODUCT.md code=LINK_REPLACED content=equal" in checked.stdout
    assert "DESIGN.md code=LINK_DANGLING" in checked.stdout
    assert ".impeccable code=LINK_REPLACED content=differs" in checked.stdout
    assert tree(root) == before
    linked = run(root, shell=shell)
    assert linked.returncode == 1
    assert tree(root) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper")
def test_source_absence_stale_missing_wrong_and_type_mismatch(tmp_path: Path) -> None:
    root, source = repository(tmp_path)
    (source / "DESIGN.md").unlink()
    (source / ".impeccable/config.json").unlink()
    (source / ".impeccable").rmdir()
    (root / "DESIGN.md").symlink_to("absent")
    (root / ".impeccable").write_text("occupied")
    before = tree(root)
    result = run(root, "--check")
    assert result.returncode == 1
    assert "PRODUCT.md code=LINK_MISSING" in result.stdout
    assert "DESIGN.md code=LINK_STALE" in result.stdout
    assert ".impeccable code=LINK_OCCUPIED" in result.stdout
    assert "code=EXCLUDE_MISSING" in result.stdout
    assert tree(root) == before
    result = run(root)
    assert result.returncode == 1
    assert (root / "PRODUCT.md").is_symlink()  # Eligible entries progress despite occupied peers.
    (root / "PRODUCT.md").unlink()
    (root / "PRODUCT.md").symlink_to(str(source / "PRODUCT.md"))
    assert "PRODUCT.md code=LINK_WRONG_TARGET" in run(root, "--check").stdout
    (root / "PRODUCT.md").unlink()
    (root / "PRODUCT.md").mkdir()
    assert "PRODUCT.md code=LINK_REPLACED content=type_mismatch" in run(root, "--check").stdout
    (root / "DESIGN.md").unlink()
    assert "DESIGN.md code=LINK_ABSENT" in run(root, "--check").stdout


@pytest.mark.parametrize("shell", SHELLS)
def test_newline_foreign_target_is_distinct_with_native_and_gnu_ls(tmp_path: Path, shell: str) -> None:
    root, source = repository(tmp_path, "docs/source -> context")
    (source / "PRODUCT.md\n").write_text("foreign")
    (root / "PRODUCT.md").symlink_to("docs/source -> context/PRODUCT.md\n")
    util_dirs: list[Path | None] = [None]
    if gnu_ls := shutil.which("gls"):
        utilities = tmp_path / "gnu-utils"
        utilities.mkdir()
        (utilities / "ls").symlink_to(gnu_ls)
        util_dirs.append(utilities)
    for utilities in util_dirs:
        env = {"PATH": f"{utilities}:{os.environ['PATH']}"} if utilities else {}
        before = tree(root)
        result = run(root, "--check", "docs/source -> context", shell=shell, extra_env=env)
        assert result.returncode == 1
        assert "PRODUCT.md code=LINK_WRONG_TARGET" in result.stdout
        assert "foreign" not in result.stdout
        assert len(result.stdout.splitlines()) == 7
        assert tree(root) == before


def test_tracked_root_is_preserved_and_source_content_never_changes(tmp_path: Path) -> None:
    root, source = repository(tmp_path)
    (root / "PRODUCT.md").write_text("tracked root\n")
    git(root, "add", "PRODUCT.md")
    git(root, "commit", "-qm", "root context")
    source_before = tree(source)
    result = run(root)
    assert result.returncode == 1
    assert "PRODUCT.md code=LINK_TRACKED action=UNTRACK_MANUALLY" in result.stdout
    assert (root / "PRODUCT.md").read_text() == "tracked root\n"
    assert tree(source) == source_before
    assert git(root, "ls-files", "PRODUCT.md") == "PRODUCT.md"


def test_linked_worktree_links_its_own_source_and_shared_exclude(tmp_path: Path) -> None:
    root, _ = repository(tmp_path)
    linked = tmp_path / "linked worktree"
    git(root, "worktree", "add", "-qb", "other", str(linked))
    # This fixture's worktree lifecycle is local Git only, without devkit or hooks.
    result = run(linked / "docs")
    assert result.returncode == 0, result
    assert os.readlink(linked / "PRODUCT.md") == "docs/reference/materials/impeccable/PRODUCT.md"
    assert (linked / "PRODUCT.md").resolve() == linked / "docs/reference/materials/impeccable/PRODUCT.md"
    assert not (root / "PRODUCT.md").exists()
    assert (root / ".git/info/exclude").read_bytes().endswith(PATTERNS)


@pytest.mark.parametrize("args", [("--bad",), ("one", "two"), ("--check", "--bad"), ("",)])
def test_invalid_arguments_do_not_mutate(tmp_path: Path, args: tuple[str, ...]) -> None:
    root, _ = repository(tmp_path)
    before = tree(root)
    result = run(root, *args)
    assert result.returncode == 2
    assert tree(root) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper")
def test_source_preflight_bounds_paths_and_accepts_explicit_dash_path(tmp_path: Path) -> None:
    root, source = repository(tmp_path, "-context")
    assert run(root, "--", "-context").returncode == 0
    assert run(root, "--check", "./docs/../-context").returncode == 2  # Missing physical parent.
    (root / "docs").mkdir()
    assert run(root, "--check", "./docs/../-context").returncode == 0
    outside = tmp_path / "outside"
    outside.mkdir()
    (root / "escape").symlink_to(outside, target_is_directory=True)
    for name in ("escape", ".", ".git", "missing"):
        before = tree(root)
        assert run(root, name).returncode == 2
        assert tree(root) == before
    (source / "PRODUCT.md").unlink()
    (source / "PRODUCT.md").symlink_to(outside / "secret")
    before = tree(root)
    assert run(root, "--", "-context").returncode == 2
    assert tree(root) == before
    git(root, "config", "core.symlinks", "false")
    assert "LINK_SYMLINKS_DISABLED" in run(root, "--", "-context").stdout
    assert "LINK_NOT_WORKTREE" in run(tmp_path).stdout


def test_source_control_characters_and_wrong_types_refuse_before_links(tmp_path: Path) -> None:
    root, source = repository(tmp_path)
    bad_source = root / "line\nbreak"
    source.rename(bad_source)
    before = tree(root)
    assert "LINK_SOURCE_INVALID" in run(root, str(bad_source)).stdout
    assert tree(root) == before
    bad_source.rename(source)
    (source / "PRODUCT.md").unlink()
    (source / "PRODUCT.md").mkdir()
    before = tree(root)
    assert run(root).returncode == 2
    assert tree(root) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#bounded-context-setup")
def test_excludes_preserve_unterminated_bytes_deduplicate_and_respect_lock(tmp_path: Path) -> None:
    root, _ = repository(tmp_path)
    exclude = root / ".git/info/exclude"
    exclude.write_bytes(b"# keep\n/DESIGN.md\nunrelated")
    lock = Path(f"{exclude}.impeccable-context.lock")
    lock.mkdir()
    before = tree(root)
    assert "LINK_EXCLUDE_BUSY" in run(root).stdout
    assert tree(root) == before
    lock.rmdir()
    assert run(root).returncode == 0
    assert exclude.read_bytes() == b"# keep\n/DESIGN.md\nunrelated\n/PRODUCT.md\n/.impeccable\n"
    before = tree(root)
    assert run(root).returncode == 0
    assert tree(root) == before


def test_io_failure_keeps_completed_link_and_releases_only_owned_lock(tmp_path: Path) -> None:
    root, _ = repository(tmp_path)
    utilities = tmp_path / "fault-utils"
    utilities.mkdir()
    ln = utilities / "ln"
    ln.write_text('#!/bin/sh\ncase "$4" in ./DESIGN.md) exit 1 ;; esac\nexec /bin/ln "$@"\n')
    ln.chmod(0o755)
    result = run(root, extra_env={"PATH": f"{utilities}:{os.environ['PATH']}"})
    assert result.returncode == 2
    assert "PRODUCT.md code=LINK_CREATED" in result.stdout
    assert "LINK_IO_FAILED" in result.stdout
    assert (root / "PRODUCT.md").is_symlink()
    assert not (root / "DESIGN.md").exists()
    assert not Path(f"{root / '.git/info/exclude'}.impeccable-context.lock").exists()


def test_replaced_directory_comparison_disables_external_diff(tmp_path: Path) -> None:
    root, source = repository(tmp_path)
    shutil.copytree(source / ".impeccable", root / ".impeccable")
    marker = root / "external-diff-ran"
    git(root, "config", "diff.external", f"touch {marker}")
    before = tree(root)
    result = run(root, "--check")
    assert ".impeccable code=LINK_REPLACED content=equal" in result.stdout
    assert tree(root) == before
    assert not marker.exists()


def test_file_difference_and_failed_directory_inspection_are_distinct(tmp_path: Path) -> None:
    root, source = repository(tmp_path)
    (root / "PRODUCT.md").write_text("different product\n")
    shutil.copytree(source / ".impeccable", root / ".impeccable")
    utilities = tmp_path / "diagnostic-utils"
    utilities.mkdir()
    real_git = shutil.which("git")
    assert real_git
    wrapper = utilities / "git"
    wrapper.write_text(
        '#!/bin/sh\ncase "$*" in *diff*--no-index*) printf "cannot read nested file\\n" >&2; exit 1;; esac\n'
        'exec "$CONTEXT_TEST_GIT" "$@"\n'
    )
    wrapper.chmod(0o755)
    before = tree(root)
    result = run(root, "--check", extra_env={"PATH": f"{utilities}:{os.environ['PATH']}", "CONTEXT_TEST_GIT": real_git})
    assert result.returncode == 2
    assert "PRODUCT.md code=LINK_REPLACED content=differs" in result.stdout
    assert "code=LINK_INSPECTION_FAILED exit=2" in result.stdout
    assert ".impeccable code=LINK_REPLACED" not in result.stdout
    assert tree(root) == before


def test_lock_creation_io_failure_is_not_reported_busy(tmp_path: Path) -> None:
    root, _ = repository(tmp_path)
    utilities = tmp_path / "mkdir-fault-utils"
    utilities.mkdir()
    shim = utilities / "mkdir"
    shim.write_text('#!/bin/sh\ncase "$1" in *.impeccable-context.lock) exit 1;; esac\nexec /bin/mkdir "$@"\n')
    shim.chmod(0o755)
    before = tree(root)
    result = run(root, extra_env={"PATH": f"{utilities}:{os.environ['PATH']}"})
    assert result.returncode == 2
    assert "code=LINK_IO_FAILED exit=2 action=CHECK_PERMISSIONS" in result.stdout
    assert "LINK_EXCLUDE_BUSY" not in result.stdout
    assert tree(root) == before


def test_directory_difference_does_not_hide_unreadable_later_content(tmp_path: Path) -> None:
    root, source = repository(tmp_path)
    original = source / ".impeccable"
    (original / "aaa").write_text("source")
    (original / "zzz").write_text("secret")
    replaced = root / ".impeccable"
    shutil.copytree(original, replaced)
    (replaced / "aaa").write_text("replacement")
    (replaced / "zzz").chmod(0)
    try:
        before = tree_without_unreadable(root, replaced / "zzz")
        result = run(root, "--check")
        assert result.returncode == 2
        assert "code=LINK_INSPECTION_FAILED exit=2" in result.stdout
        assert ".impeccable code=LINK_REPLACED" not in result.stdout
        assert tree_without_unreadable(root, replaced / "zzz") == before
    finally:
        (replaced / "zzz").chmod(0o600)


def tree_without_unreadable(root: Path, unreadable: Path) -> dict[str, tuple[int, int, bytes | str]]:
    # Keep the fixture unreadable while observing every other file and its own metadata.
    result = {}
    for path in root.rglob("*"):
        metadata = path.lstat()
        value = (
            os.readlink(path)
            if path.is_symlink()
            else path.read_bytes()
            if path.is_file() and path != unreadable
            else b""
        )
        result[path.relative_to(root).as_posix()] = (metadata.st_mode, metadata.st_mtime_ns, value)
    return result


def test_grouped_context_and_competing_sources(tmp_path: Path) -> None:
    root, source = repository(tmp_path, "docs/reference/materials/impeccable")
    assert run(root).returncode == 0
    assert (root / "PRODUCT.md").resolve() == source / "PRODUCT.md"
    old = root / "docs/materials/impeccable"
    (old / ".impeccable").mkdir(parents=True)
    before = tree(root)
    assert run(root).returncode == run(root, "--check").returncode == 0
    assert tree(root) == before
    (old / ".impeccable/config.json").write_text("{}")
    before = tree(root)
    blocked = run(root)
    assert blocked.returncode == 2
    assert "docs/materials/impeccable" in blocked.stderr and "manually" in blocked.stderr
    assert run(root, "--check").returncode == 0
    assert tree(root) == before


def test_previous_context_is_not_the_default_source(tmp_path: Path) -> None:
    root, _ = repository(tmp_path, "docs/materials/impeccable")
    before = tree(root)
    assert run(root).returncode == 2
    assert tree(root) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper")
@pytest.mark.parametrize("spelling", ["relative", "absolute", "alias", "previous"])
def test_explicit_source_cannot_bypass_a_competing_copy(tmp_path: Path, spelling: str) -> None:
    root, source = repository(tmp_path)
    previous = root / "docs/materials/impeccable"
    previous.mkdir(parents=True)
    (previous / "PRODUCT.md").write_text("Competing product context.")
    (root / "alias").symlink_to(source)
    argument = {
        "relative": str(source.relative_to(root)),
        "absolute": str(source),
        "alias": "alias",
        "previous": str(previous),
    }[spelling]
    before = tree(root)
    result = run(root, argument)
    assert result.returncode == 2 and "LINK_SOURCE_INVALID" in result.stdout
    assert "docs/materials/impeccable" in result.stderr and "manually" in result.stderr
    assert tree(root) == before
    previous.rename(root / "saved")
    assert run(root, str(source)).returncode == 0
    assert run(root, "--check", str(source)).returncode == 0


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper", "CAP-DOCS-docs-bundle#conflicting-roots")
@pytest.mark.parametrize("failure", ["disabled", "escape"])
def test_competing_default_precedes_other_setup_failures(tmp_path: Path, failure: str) -> None:
    root, source = repository(tmp_path)
    if failure == "disabled":
        git(root, "config", "core.symlinks", "false")
    else:
        source.symlink_to(source.rename(tmp_path / "outside"), target_is_directory=True)
    (root / "alias").symlink_to(source)
    previous = root / "docs/materials/impeccable"
    previous.mkdir(parents=True)
    (previous / "PRODUCT.md").write_text("Competing product context.")
    before = tree(tmp_path)
    for args in ((), (str(source),), ("alias",)):
        result = run(root, *args)
        assert result.returncode == 2 and "code=LINK_SOURCE_INVALID exit=2 action=FIX_SOURCE" in result.stdout
        assert "from docs/materials/impeccable manually to docs/reference/materials/impeccable" in result.stderr
        assert tree(tmp_path) == before

    previous.rename(root / "saved")
    before = tree(tmp_path)
    code = "LINK_SYMLINKS_DISABLED" if failure == "disabled" else "LINK_SOURCE_INVALID"
    for args in ((), (str(source),), ("alias",)):
        result = run(root, *args)
        assert result.returncode == 2 and f"code={code} exit=2" in result.stdout
        assert "manually" not in result.stderr
        assert tree(tmp_path) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper", "CAP-DOCS-docs-bundle#conflicting-roots")
@pytest.mark.parametrize("location", ["steering/context", "packages/demo/_archive/steering/context"])
def test_redirect_into_previous_prefix_precedes_disabled_symlinks(tmp_path: Path, location: str) -> None:
    root, source = repository(tmp_path, f"docs/{location}")
    grouped = root / "docs/reference/materials/impeccable"
    grouped.parent.mkdir(parents=True)
    grouped.symlink_to(source, target_is_directory=True)
    (root / "alias").symlink_to(grouped, target_is_directory=True)
    git(root, "config", "core.symlinks", "false")
    before = tree(root)
    for args in ((), (str(grouped),), ("alias",)):
        for mode in ((), ("--check",)):
            result = run(root, *mode, *args)
            assert result.returncode == 2 and "code=LINK_SOURCE_INVALID exit=2 action=FIX_SOURCE" in result.stdout
            assert f"from docs/{location} manually to docs/reference/materials/impeccable" in result.stderr
            assert tree(root) == before


def test_unrelated_custom_source_is_independent_of_previous_default(tmp_path: Path) -> None:
    root, source = repository(tmp_path, "context")
    previous = root / "docs/materials/impeccable"
    previous.mkdir(parents=True)
    (previous / "PRODUCT.md").write_text("Previous product context.")
    assert run(root, str(source)).returncode == 0
    assert (root / "PRODUCT.md").resolve() == source / "PRODUCT.md"


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper")
@pytest.mark.parametrize("layout", ["missing", "grouped-link", "previous-link"])
def test_preflight_identifies_requested_and_physical_context_before_setup(tmp_path: Path, layout: str) -> None:
    root, previous = repository(tmp_path, "docs/materials/impeccable")
    grouped = root / "docs/reference/materials/impeccable"
    if layout != "missing":
        grouped.mkdir(parents=True)
        (grouped / "PRODUCT.md").write_text("Grouped context.")
        linked = grouped if layout == "grouped-link" else previous
        target = linked.rename(root / "physical-context")
        linked.symlink_to(target)
        (root / "alias").symlink_to(target)

    before = tree(root)
    arguments = [
        str(grouped.relative_to(root)),
        str(grouped),
        "./docs//reference/./materials//impeccable/.",
        str(previous.relative_to(root)),
        str(previous),
        f"{root}//docs/./materials/impeccable/",
    ]
    if layout != "missing":
        arguments.extend(["physical-context", "alias"])
        check = run(root, "--check", str(grouped))
        assert check.returncode == 1 and "LINK_MISSING" in check.stdout
    for argument in arguments:
        result = run(root, argument)
        assert result.returncode == 2 and "LINK_SOURCE_INVALID" in result.stdout, argument
        assert "docs/materials/impeccable" in result.stderr and "manually" in result.stderr, argument
        assert tree(root) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper")
@pytest.mark.parametrize("ancestor", [False, True])
@pytest.mark.parametrize("real_grouped", [False, True])
@pytest.mark.parametrize("alias", ["none", "docs", "grouped"])
def test_inspection_distinguishes_the_direction_of_a_context_redirect(
    tmp_path: Path, real_grouped: bool, ancestor: bool, alias: str
) -> None:
    grouped = "docs/reference/materials/impeccable"
    previous = "docs/materials/impeccable"
    root, source = repository(tmp_path, grouped if real_grouped else previous)
    if alias == "docs":
        docs = root / "docs"
        docs.symlink_to(docs.rename(root / "content"), target_is_directory=True)
    if real_grouped:
        if alias == "grouped":
            source.rename(source.with_name("context"))
            source.symlink_to("context", target_is_directory=True)
        assert run(root).returncode == 0
        assert run(root, "--check").returncode == run(root, "--check", str(source)).returncode == 0
    link = root / (previous if real_grouped else grouped)
    if ancestor:
        link, source = link.parent, source.parent
    link.parent.mkdir(parents=True, exist_ok=True)
    if alias == "grouped" and not real_grouped:
        (root / "redirect").symlink_to(source, target_is_directory=True)
        source = root / "redirect"
    link.symlink_to(source, target_is_directory=True)

    before = tree(root)
    for name in (grouped, previous):
        for argument in (name, str(root / name), name.replace("materials/", "materials/../materials/")):
            blocked = run(root, argument)
            assert blocked.returncode == 2 and "manually" in blocked.stderr
            check = run(root, "--check", argument)
            if real_grouped and name == grouped:
                assert check.returncode == 0 and "LINK_CLEAN" in check.stdout
            else:
                assert check.returncode == 2 and "LINK_SOURCE_INVALID" in check.stdout
            assert tree(root) == before
    assert run(root).returncode == 2
    assert run(root, "--check").returncode == (0 if real_grouped else 2)
    assert tree(root) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper")
def test_missing_context_with_parent_traversal_reports_manual_move(tmp_path: Path) -> None:
    root, _ = repository(tmp_path, "docs/materials/impeccable")
    (root / "docs/reference/materials").mkdir(parents=True)
    candidate = "docs/reference/materials/../materials/impeccable"
    before = tree(root)
    for argument in (candidate, str(root / candidate)):
        blocked = run(root, argument)
        assert blocked.returncode == 2 and "LINK_SOURCE_INVALID" in blocked.stdout
        assert "docs/materials/impeccable" in blocked.stderr and "manually" in blocked.stderr
        assert tree(root) == before


@pytest.mark.contract("CAP-DLV-uiux-improvement#context-link-helper", "CAP-DOCS-docs-bundle#root-selection")
@pytest.mark.parametrize("shared_docs", [False, True])
@pytest.mark.parametrize(
    ("location", "chain"),
    [
        *((kind, False) for kind in GROUPED if kind != "decisions"),
        ("steering/context", True),
        ("decisions/2026-12", False),
        ("_archive/decisions/2026-12/context", True),
        ("work/roadmap/_archive", False),
        ("packages/example/work/roadmap/_archive/context", False),
        ("packages/example/decisions/2026-12/context", False),
        ("packages/example/_archive/steering/context", True),
        ("materials/context", False),
        ("materials/context", True),
        ("_archive/materials/context", False),
        ("packages/example/materials/context", False),
        ("packages/example/_archive/materials/context", False),
    ],
)
def test_grouped_redirect_refuses_the_same_previous_prefixes_as_docs_root(
    tmp_path: Path, location: str, chain: bool, shared_docs: bool
) -> None:
    root, source = repository(tmp_path, f"docs/{location}")
    docs = root / "docs"
    # Check the physical prefix before adding links that would themselves block a docs write.
    with pytest.raises(ConfigError, match="Old document path"):
        check_docs_root(docs / "packages/example" if location.startswith("packages/") else docs)
    if shared_docs:
        docs.symlink_to(docs.rename(root / "content"), target_is_directory=True)
    grouped = docs / "reference/materials/impeccable"
    grouped.parent.mkdir(parents=True, exist_ok=True)
    previous = docs / "materials/impeccable"
    if chain:
        previous.parent.mkdir(parents=True, exist_ok=True)
        previous.symlink_to(os.path.relpath(source, previous.parent), target_is_directory=True)
    grouped.symlink_to(previous if chain else source, target_is_directory=True)
    (root / "alias").symlink_to(grouped, target_is_directory=True)

    before = tree(root)
    for args in ((), (str(grouped),), ("alias",), (str(source),)):
        for mode in ((), ("--check",)):
            result = run(root, *mode, *args)
            assert result.returncode == 2 and "LINK_SOURCE_INVALID" in result.stdout
            # Setup sees the competing name first. Only a grouped inspection reaches its destination.
            grouped_check = mode and args in ((), (str(grouped),))
            blocked = "docs/materials/impeccable" if chain and not grouped_check else f"docs/{location}"
            assert f"from {blocked} manually to docs/reference/materials/impeccable" in result.stderr
            assert tree(root) == before
    if chain:
        result = run(root, "--check", str(previous))
        assert result.returncode == 2 and "LINK_SOURCE_INVALID" in result.stdout
        assert "from docs/materials/impeccable manually to docs/reference/materials/impeccable" in result.stderr
        assert tree(root) == before


@pytest.mark.parametrize(
    "location",
    [
        "materials-copy",
        "packages/example/reference/materials",
        "other/materials",
        "direction/decisions",
        "decisions/2026-1",
        "decisions/2026-120",
        "work/roadmap/_archive-copy",
        "_archive/work/roadmap/_archive",
        "packages/example/behavior/capabilities",
    ],
)
def test_grouped_redirect_outside_previous_prefixes_keeps_working(tmp_path: Path, location: str) -> None:
    root, source = repository(tmp_path, f"docs/{location}/context")
    docs = root / "docs"
    check_docs_root(docs / "packages/example" if location.startswith("packages/") else docs)
    grouped = docs / "reference/materials/impeccable"
    grouped.parent.mkdir(parents=True, exist_ok=True)
    grouped.symlink_to(source, target_is_directory=True)
    assert run(root).returncode == 0
    assert (root / "PRODUCT.md").resolve() == source / "PRODUCT.md"
    before = tree(root)
    assert run(root, "--check").returncode == run(root, "--check", str(grouped)).returncode == 0
    assert tree(root) == before
