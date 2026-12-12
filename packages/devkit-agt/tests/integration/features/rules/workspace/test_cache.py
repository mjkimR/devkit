from __future__ import annotations

import ast
import unicodedata
from pathlib import Path

import pytest
from devkit.advisory import ActionMode
from devkit_agt.features.rules import PinnedWriteError, RuleContext, WorkspaceCache
from devkit_agt.features.rules.models.snapshot import Snapshot
from devkit_core.core import FrontmatterError, UnsafePathError
from testsupport.rules import init_repo, write


def test_cache_read_text_and_invalidation(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    doc_path = temp_workspace / "sample.md"
    doc_path.write_text("initial content", encoding="utf-8")

    # First read
    assert workspace_cache.read_text("sample.md") == "initial content"

    # Modify underlying file directly
    doc_path.write_text("updated content", encoding="utf-8")
    # Cached value should still be returned
    assert workspace_cache.read_text("sample.md") == "initial content"

    # Invalidate cache
    workspace_cache.invalidate("sample.md")
    assert workspace_cache.read_text("sample.md") == "updated content"


def test_cache_frontmatter_parsing(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    doc_path = temp_workspace / "doc.md"
    content = "---\nid: UC-test\ntitle: Test Use Case\nstatus: active\n---\n\n# Body here"
    doc_path.write_text(content, encoding="utf-8")

    fm = workspace_cache.get_frontmatter("doc.md")
    assert fm is not None
    assert fm["id"] == "UC-test"
    assert fm["title"] == "Test Use Case"


def test_cache_markdown_links(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    doc_path = temp_workspace / "doc.md"
    content = "Check [Auth guide](./guides/auth.md) and [External](https://example.com)."
    doc_path.write_text(content, encoding="utf-8")

    links = workspace_cache.get_links("doc.md")
    assert len(links) == 2
    assert links[0].text == "Auth guide"
    assert links[0].target == "./guides/auth.md"
    assert links[1].text == "External"
    assert links[1].target == "https://example.com"


def test_frontmatter_delimiters_inside_values(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    (temp_workspace / "doc.md").write_text('---\ntitle: "before---after"\n---\n# Body\n')
    assert workspace_cache.get_frontmatter("doc.md") == {"title": "before---after"}


def test_file_listing_cached_and_invalidated(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    (temp_workspace / "b.md").touch()
    ignored = temp_workspace / ".venv"
    ignored.mkdir()
    (ignored / "ignored.md").touch()
    assert workspace_cache.find_files(temp_workspace) == [temp_workspace / "b.md"]
    (temp_workspace / "a.md").touch()
    assert workspace_cache.find_files(temp_workspace) == [temp_workspace / "b.md"]
    workspace_cache.invalidate("a.md")
    assert workspace_cache.find_files(temp_workspace) == [temp_workspace / "a.md", temp_workspace / "b.md"]


def test_frontmatter_uses_the_core_grammar(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    write(temp_workspace, "indented.md", " ---\ntitle: x\n---\n")
    write(temp_workspace, "unclosed.md", "---\njust a thematic break\n")
    write(temp_workspace, "scalar.md", "---\nIntro text\n---\nbody\n")
    write(temp_workspace, "dup.md", "---\na:\n  b: 1\n  b: 2\n---\n")
    assert workspace_cache.get_frontmatter("indented.md") is None
    assert workspace_cache.get_frontmatter("missing.md") is None
    for name in ("unclosed.md", "scalar.md", "dup.md"):
        with pytest.raises(FrontmatterError):
            workspace_cache.get_frontmatter(name)


def test_scans_skip_devkit_and_git_ignored_files(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo")
    write(root, ".gitignore", "venv/\nbuild/\n")
    write(root, "docs/a.md", "x\n")
    write(root, "untracked.md", "x\n")
    write(root, "venv/lib/site.md", "x\n")
    write(root, "build/out.md", "x\n")
    write(root, ".devkit/managed/b/guide.md", "x\n")
    cache = WorkspaceCache(root)
    assert [p.relative_to(root).as_posix() for p in cache.find_files(root)] == [
        "README.md",
        "docs/a.md",
        "untracked.md",
    ]
    unfiltered = WorkspaceCache(root, git_filter=False)
    assert "venv/lib/site.md" in [p.relative_to(root).as_posix() for p in unfiltered.find_files(root)]


def test_scans_skip_symlinks_resolving_outside(tmp_path: Path) -> None:
    root = tmp_path / "ws"
    write(tmp_path, "outside.md", "x\n")
    write(root, "docs/real.md", "x\n")
    (root / "docs/out.md").symlink_to(tmp_path / "outside.md")
    (root / "docs/in.md").symlink_to("real.md")
    cache = WorkspaceCache(root)
    assert [p.name for p in cache.find_files(root)] == ["in.md", "real.md"]
    (root / "linkdir").symlink_to(tmp_path)
    assert cache.find_files(root / "linkdir") == []
    git_cache = WorkspaceCache(init_repo(tmp_path / "repo"))
    assert git_cache.find_files(tmp_path / "repo" / ".." / "ws") == []


def test_an_unlistable_symlink_elsewhere_never_breaks_a_scan(tmp_path: Path) -> None:
    root = tmp_path / "ws"
    write(root, "docs/a.md", "x\n")
    (root / "other").mkdir()
    (root / "other/loop.md").symlink_to("loop.md")
    cache = WorkspaceCache(root, git_filter=False)
    assert [p.name for p in cache.find_files(root / "docs")] == ["a.md"]
    assert [p.name for p in cache.find_files(root)] == ["a.md"]


def test_a_root_spelled_otherwise_than_on_disk_lists_under_its_own_spelling(tmp_path: Path) -> None:
    root = tmp_path / "ws"
    write(root, "docs/a.md", "x\n")
    cache = WorkspaceCache(root, git_filter=False)
    cache.find_files(root)
    spelled = root / "DOCS"
    expected = [spelled / "a.md"] if spelled.is_dir() else []  # case-insensitive file systems only
    assert cache.find_files(spelled) == expected


def test_scans_match_git_names_in_any_unicode_normalization(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo")
    nfd = unicodedata.normalize("NFD", "café.md")
    write(root, nfd, "x\n")
    cache = WorkspaceCache(root)
    assert [unicodedata.normalize("NFC", p.name) for p in cache.find_files(root)] == ["README.md", "café.md"]


def test_write_text_is_exact_and_never_under_devkit(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    workspace_cache.write_text("a.md", "one\r\ntwo\n")
    assert (temp_workspace / "a.md").read_bytes() == b"one\r\ntwo\n"
    with pytest.raises(PinnedWriteError, match=r"under \.devkit/") as refused:
        workspace_cache.write_text(".devkit/managed/x.md", "x")
    assert refused.value.code == "RULES_PINNED_WRITE_REFUSED" and refused.value.mode is ActionMode.BLOCKED
    assert not (temp_workspace / ".devkit").exists()


def test_write_text_replaces_atomically_and_keeps_the_mode(
    temp_workspace: Path, workspace_cache: WorkspaceCache, monkeypatch: pytest.MonkeyPatch
) -> None:
    import os
    import stat

    target = temp_workspace / "doc.md"
    target.write_bytes(b"old\n")
    target.chmod(0o640)
    workspace_cache.write_text("doc.md", "new\n")
    assert target.read_bytes() == b"new\n" and stat.S_IMODE(target.stat().st_mode) == 0o640

    def fail(src: object, dst: object) -> None:
        raise OSError("replace failed")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError):
        workspace_cache.write_text("doc.md", "partial\n")
    assert target.read_bytes() == b"new\n"
    assert sorted(p.name for p in temp_workspace.iterdir() if p.name.startswith(".doc.md")) == []


def test_write_text_refuses_a_path_that_resolves_outside_the_workspace(tmp_path: Path) -> None:
    root = tmp_path / "ws"
    outside = tmp_path / "outside.md"
    outside.write_text("keep\n", encoding="utf-8")
    write(root, "x.md", "x\n")
    (root / "link.md").symlink_to(outside)
    (root / "out").symlink_to(tmp_path)
    cache = WorkspaceCache(root)
    for path in ("link.md", "out/new.md", "../escape.md", outside):
        with pytest.raises(UnsafePathError) as refused:
            cache.write_text(path, "changed\n")
        assert refused.value.code == "PATH_UNSAFE"
    assert outside.read_text(encoding="utf-8") == "keep\n"
    assert not (tmp_path / "new.md").exists() and not (tmp_path / "escape.md").exists()


def test_read_text_strict(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    write(temp_workspace, "bad.md", b"caf\xe9\n")
    assert workspace_cache.read_text("bad.md") == "caf�\n"
    assert workspace_cache.read_text_strict("bad.md") is None


def test_transient_devkit_files_and_explicit_ignored_targets_are_scanned(tmp_path: Path) -> None:
    root = init_repo(tmp_path / "repo")
    write(root, ".gitignore", ".devkit/transient/\n")
    write(root, ".devkit/transient/work/unit/tasks.md", "x\n")
    write(root, ".devkit/overrides/b/rule.md", "x\n")
    cache = WorkspaceCache(root)
    assert ".devkit/transient/work/unit/tasks.md" not in [
        p.relative_to(root).as_posix() for p in cache.find_files(root)
    ]
    cache.add_explicit([".devkit/transient/work/unit/tasks.md", ".devkit/overrides/b/rule.md"])
    assert [p.relative_to(root).as_posix() for p in cache.find_files(root)] == [
        ".devkit/transient/work/unit/tasks.md",
        "README.md",
    ]
    with pytest.raises(PinnedWriteError):
        cache.write_text(".devkit/overrides/b/rule.md", "y")


def test_an_explicit_target_in_another_normalization_is_listed_once(tmp_path: Path) -> None:
    root = tmp_path / "ws"
    write(root, unicodedata.normalize("NFD", "café.md"), "x\n")
    cache = WorkspaceCache(root)
    cache.add_explicit([unicodedata.normalize("NFC", "café.md")])
    found = cache.find_files(root)
    assert [unicodedata.normalize("NFC", p.name) for p in found] == ["café.md"]


def test_only_command_line_targets_are_listed_inside_dependency_directories(tmp_path: Path) -> None:
    root = tmp_path / "ws"
    write(root, "node_modules/pkg/README.md", "x\n")
    write(root, "docs/a.md", "x\n")
    target = ["node_modules/pkg/README.md"]
    named = RuleContext(workspace_root=root, changed_files=target, cache=WorkspaceCache(root))
    assert [p.relative_to(root).as_posix() for p in named.cache.find_files(root)] == [
        "docs/a.md",
        "node_modules/pkg/README.md",
    ]
    snapshot = Snapshot(root, "staged", "0" * 40, "0" * 40, tuple(target), (), ())
    diffed = RuleContext(workspace_root=root, changed_files=target, cache=WorkspaceCache(root), snapshot=snapshot)
    assert diffed.changed_files == target
    assert [p.relative_to(root).as_posix() for p in diffed.cache.find_files(root)] == ["docs/a.md"]


def _dump(tree: ast.AST) -> str:
    return ast.dump(tree, include_attributes=True)


@pytest.fixture
def parse_calls(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Names of the exec-mode ``ast.parse`` calls made while the test runs."""
    calls: list[str] = []
    original = ast.parse

    def counting(source: str | bytes, filename: str = "<unknown>", mode: str = "exec", **kwargs: object) -> ast.AST:
        if mode == "exec":
            calls.append(str(filename))
        return original(source, filename, mode, **kwargs)  # type: ignore[call-overload]

    monkeypatch.setattr(ast, "parse", counting)
    return calls


@pytest.fixture
def resolve_calls(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Paths ``Path.resolve`` was called on while the test runs."""
    calls: list[str] = []
    original = Path.resolve

    def counting(self: Path, strict: bool = False) -> Path:
        calls.append(str(self))
        return original(self, strict=strict)

    monkeypatch.setattr(Path, "resolve", counting)
    return calls


def test_python_ast_is_one_shared_tree_per_file(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    write(temp_workspace, "pkg/mod.py", "import os\n\n\ndef run() -> int:\n    return 1\n")
    tree = workspace_cache.get_python_ast("pkg/mod.py")
    assert workspace_cache.get_python_ast(temp_workspace / "pkg/mod.py") is tree
    assert _dump(tree) == _dump(ast.parse((temp_workspace / "pkg/mod.py").read_bytes()))


@pytest.mark.contract("CAP-GOV-rules-engine#session-caching")
def test_python_ast_remembers_a_syntax_error(
    temp_workspace: Path, workspace_cache: WorkspaceCache, parse_calls: list[str]
) -> None:
    write(temp_workspace, "pkg/bad.py", "def broken(:\n")
    raised: list[SyntaxError] = []
    for _ in range(3):
        with pytest.raises(SyntaxError) as info:
            workspace_cache.get_python_ast("pkg/bad.py")
        raised.append(info.value)
    assert parse_calls == ["pkg/bad.py"]
    assert len({id(error) for error in raised}) == 3
    assert {(type(error), error.args) for error in raised} == {(type(raised[0]), raised[0].args)}
    assert raised[0].filename == "pkg/bad.py" and raised[0].lineno == 1


def test_python_ast_of_a_missing_file_is_not_remembered(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    for _ in range(2):
        with pytest.raises(FileNotFoundError):
            workspace_cache.get_python_ast("pkg/missing.py")
    write(temp_workspace, "pkg/missing.py", "VALUE = 1\n")
    workspace_cache.invalidate("pkg/missing.py")
    assert isinstance(workspace_cache.get_python_ast("pkg/missing.py").body[0], ast.Assign)


def test_python_ast_reads_source_as_cpython_does(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    (temp_workspace / "bom.py").write_bytes(b"\xef\xbb\xbfVALUE = 'x'\n")
    tree = workspace_cache.get_python_ast("bom.py")
    assert isinstance(tree.body[0], ast.Assign)


@pytest.mark.parametrize("drop", ["invalidate", "invalidate_many", "write_text", "invalidate_all"])
def test_python_ast_is_dropped_on_invalidation(
    temp_workspace: Path, workspace_cache: WorkspaceCache, drop: str
) -> None:
    write(temp_workspace, "mod.py", "OLD = 1\n")
    old = workspace_cache.get_python_ast("mod.py")
    new_source = "NEW = 2\n"
    if drop == "write_text":
        workspace_cache.write_text("mod.py", new_source)
    else:
        (temp_workspace / "mod.py").write_text(new_source)
        if drop == "invalidate":
            workspace_cache.invalidate("mod.py")
        elif drop == "invalidate_many":
            workspace_cache.invalidate_many(["mod.py"])
        else:
            workspace_cache.invalidate_all()
    tree = workspace_cache.get_python_ast("mod.py")
    assert tree is not old
    assert _dump(tree) == _dump(ast.parse(new_source))


@pytest.mark.contract("CAP-GOV-rules-engine#session-caching")
def test_a_path_argument_resolves_once_between_invalidations(
    temp_workspace: Path, workspace_cache: WorkspaceCache, resolve_calls: list[str]
) -> None:
    write(temp_workspace, "mod.py", "VALUE = 1\n")
    for _ in range(3):
        workspace_cache.read_bytes("mod.py")
        workspace_cache.read_text("mod.py")
        workspace_cache.get_python_ast("mod.py")
    assert resolve_calls == [str(workspace_cache.workspace_root / "mod.py")]
    workspace_cache.invalidate("other.py")
    workspace_cache.read_bytes("mod.py")
    assert resolve_calls.count(str(workspace_cache.workspace_root / "mod.py")) == 2


@pytest.mark.parametrize("drop", ["invalidate", "write_text", "invalidate_all"])
def test_a_retargeted_symlink_gets_its_new_key_after_an_invalidation(tmp_path: Path, drop: str) -> None:
    root = tmp_path.resolve()
    write(root, "first.py", "FIRST = 1\n")
    write(root, "second.py", "SECOND = 2\n")
    (root / "link.py").symlink_to("first.py")
    cache = WorkspaceCache(root)
    assert cache.read_text("link.py") == "FIRST = 1\n"
    # A symlink and its target share one key.
    assert cache.get_python_ast("link.py") is cache.get_python_ast("first.py")
    (root / "link.py").unlink()
    (root / "link.py").symlink_to("second.py")
    assert cache.read_text("link.py") == "FIRST = 1\n"  # unchanged until an invalidation
    if drop == "invalidate":
        cache.invalidate("unrelated.py")
    elif drop == "write_text":
        cache.write_text("unrelated.py", "")
    else:
        cache.invalidate_all()
    assert cache.read_text("link.py") == "SECOND = 2\n"
    assert isinstance(cache.get_python_ast("link.py").body[0].targets[0], ast.Name)  # type: ignore[attr-defined]
    assert cache.get_python_ast("link.py") is cache.get_python_ast("second.py")


def test_write_text_resolves_afresh_after_a_parent_became_an_outside_symlink(tmp_path: Path) -> None:
    root = tmp_path / "root"
    outside = tmp_path / "outside"
    outside.mkdir()
    write(root, "docs/a.md", "before\n")
    cache = WorkspaceCache(root)
    assert cache.read_text("docs/a.md") == "before\n"
    (root / "docs/a.md").unlink()
    (root / "docs").rmdir()
    (root / "docs").symlink_to(outside)
    with pytest.raises(UnsafePathError) as info:
        cache.write_text("docs/a.md", "after\n")
    assert info.value.code == "PATH_UNSAFE"
    assert not (outside / "a.md").exists()


@pytest.mark.contract("CAP-GOV-rules-engine#session-caching")
def test_get_or_compute_caches_and_invalidates(tmp_path: Path) -> None:
    cache = WorkspaceCache(tmp_path)
    calls = 0

    def factory() -> dict[str, int]:
        nonlocal calls
        calls += 1
        return {"count": calls}

    # First call computes and caches
    result1 = cache.get_or_compute("test_key", factory)
    assert result1 == {"count": 1}
    assert calls == 1

    # Second call returns cached instance without re-calling factory
    result2 = cache.get_or_compute("test_key", factory)
    assert result2 is result1
    assert calls == 1

    # Invalidation drops computed cache
    cache.invalidate("any_file.txt")
    result3 = cache.get_or_compute("test_key", factory)
    assert result3 == {"count": 2}
    assert result3 is not result1
    assert calls == 2

    # Invalidate all also drops computed cache
    cache.invalidate_all()
    result4 = cache.get_or_compute("test_key", factory)
    assert result4 == {"count": 3}
    assert calls == 3


def test_get_python_nodes_returns_matching_nodes_in_traversal_order(
    temp_workspace: Path, workspace_cache: WorkspaceCache
) -> None:
    code = (
        "import sys\n"
        "from os import path\n"
        "import json\n\n"
        "class C:\n"
        "    def run(self) -> None:\n"
        "        print(sys.version)\n"
    )
    write(temp_workspace, "sample.py", code)
    nodes = workspace_cache.get_python_nodes("sample.py", ast.Import, ast.ImportFrom)
    assert len(nodes) == 3
    assert isinstance(nodes[0], ast.Import) and nodes[0].names[0].name == "sys"
    assert isinstance(nodes[1], ast.ImportFrom) and nodes[1].module == "os"
    assert isinstance(nodes[2], ast.Import) and nodes[2].names[0].name == "json"

    # Matches direct ast.walk filter
    tree = workspace_cache.get_python_ast("sample.py")
    expected = tuple(n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)))
    assert nodes == expected


def test_get_python_nodes_repeated_calls_return_identical_cached_tuple(
    temp_workspace: Path, workspace_cache: WorkspaceCache
) -> None:
    write(temp_workspace, "sample.py", "def a(): pass\ndef b(): pass\n")
    first = workspace_cache.get_python_nodes("sample.py", ast.FunctionDef)
    second = workspace_cache.get_python_nodes("sample.py", ast.FunctionDef)
    assert first is second


def test_get_python_nodes_unparsable_and_missing_files(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    write(temp_workspace, "bad.py", "def broken(:\n")
    with pytest.raises(SyntaxError):
        workspace_cache.get_python_nodes("bad.py", ast.FunctionDef)

    with pytest.raises(FileNotFoundError):
        workspace_cache.get_python_nodes("missing.py", ast.FunctionDef)


@pytest.mark.parametrize("drop", ["invalidate", "write_text", "invalidate_all"])
def test_get_python_nodes_dropped_on_invalidation(
    temp_workspace: Path, workspace_cache: WorkspaceCache, drop: str
) -> None:
    write(temp_workspace, "mod.py", "X = 1\n")
    first = workspace_cache.get_python_nodes("mod.py", ast.Assign)
    assert len(first) == 1

    if drop == "write_text":
        workspace_cache.write_text("mod.py", "X = 1\nY = 2\n")
    else:
        write(temp_workspace, "mod.py", "X = 1\nY = 2\n")
        if drop == "invalidate":
            workspace_cache.invalidate("mod.py")
        else:
            workspace_cache.invalidate_all()

    second = workspace_cache.get_python_nodes("mod.py", ast.Assign)
    assert len(second) == 2
    assert second is not first


def test_get_python_nodes_validates_arguments(temp_workspace: Path, workspace_cache: WorkspaceCache) -> None:
    write(temp_workspace, "mod.py", "A = 1\n")
    with pytest.raises(ValueError, match="at least one node type must be specified"):
        workspace_cache.get_python_nodes("mod.py")

    with pytest.raises(TypeError, match=r"expected ast\.AST subclass"):
        workspace_cache.get_python_nodes("mod.py", str)  # type: ignore[arg-type]
