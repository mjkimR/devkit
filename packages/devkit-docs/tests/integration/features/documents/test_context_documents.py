"""The ``devkit.context_documents`` provider: namespace steering directories selected by the working directory
(``ADR-namespace-steering-directories``), as a library and end to end through ``devkit get-context docs``."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from importlib.metadata import entry_points
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.base.docs_layout import check_docs_root
from devkit_dist.base.errors import ConfigError
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

from devkit_docs.base.errors import DocsConfigError
from devkit_docs.features.documents.services.context_documents import mirror, provide

CONFIG = (
    '[[tool.docs.namespaces]]\nname = "api"\npath = "packages/api"\n'
    '[[tool.docs.namespaces]]\nname = "web"\npath = "apps/web"\n'
)
API = "docs/packages/api/reference/background"
WEB = "docs/packages/web/reference/background"
GLOBAL_DOCUMENTS = [
    "docs/reference/background/glossary.md",
    *(f"docs/reference/background/topic-{n}.md" for n in range(9)),
]


@pytest.fixture
def monorepo(workspace: Path, write: Write) -> Path:
    write(".devkit/config.toml", CONFIG)
    for directory in ("docs/reference/background", API, WEB, "packages/api/src", "apps/web", "tools/other"):
        (workspace / directory).mkdir(parents=True, exist_ok=True)
    return workspace


@pytest.mark.parametrize(
    ("working", "expected"),
    [
        ("packages/api/src", ([API], [WEB])),
        ("docs/packages/api", ([API], [WEB])),
        ("apps/web", ([WEB], [API])),
        ("", ([], [API, WEB])),
        ("tools/other", ([], [API, WEB])),
    ],
    ids=["source", "docs-root", "other-package", "root", "outside-every-package"],
)
def test_the_working_directory_selects_the_namespace_to_list(
    monorepo: Path, working: str, expected: tuple[list[str], list[str]]
) -> None:
    assert provide(monorepo, monorepo / working, "docs/reference/background") == expected


def test_nothing_outside_docs_or_without_namespaces(monorepo: Path, workspace: Path, write: Write) -> None:
    assert provide(monorepo, monorepo / "packages/api", "guides") == ([], [])
    assert provide(monorepo, monorepo / "packages/api", "docs") == (["docs/packages/api"], ["docs/packages/web"])
    write(".devkit/config.toml", "")
    assert provide(workspace, workspace / "packages/api", "docs/reference/background") == ([], [])


@pytest.mark.parametrize(
    "directory",
    [
        "decisions",
        "decisions/context",
        "direction/decisions",
        "reference/materials",
        "decisions/2026-1",
        "decisions/2026-120/context",
        "_archive/decisions/context",
        "work/roadmap/_archive-copy",
        "_archive/work/roadmap/_archive",
    ],
)
def test_generic_context_mirrors_are_listed_and_mentioned(monorepo: Path, directory: str) -> None:
    api = f"docs/packages/api/{directory}"
    web = f"docs/packages/web/{directory}"
    assert provide(monorepo, monorepo / "packages/api", f"docs/{directory}") == ([api], [web])
    assert provide(monorepo, monorepo, f"docs/{directory}") == ([], [api, web])


@pytest.mark.parametrize(
    "directory",
    [
        "steering",
        "_archive/steering/context",
        "decisions/2026-12",
        "decisions/2026-12/context",
        "_archive/decisions/2026-12/context",
        "work/roadmap/_archive",
        "work/roadmap/_archive/context",
    ],
)
def test_previous_context_directories_have_no_package_mirrors(monorepo: Path, directory: str) -> None:
    assert provide(monorepo, monorepo / "packages/api", f"docs/{directory}") == ([], [])


def test_a_malformed_registry_raises_docs_config_invalid(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "global"\npath = "x"\n')
    with pytest.raises(DocsConfigError):
        provide(workspace, workspace, "docs/reference/background")


def test_mirror_follows_living_path() -> None:
    from devkit_docs.features.documents.models.namespace import Namespace

    api = Namespace("api", "packages/api")
    assert mirror(api, "docs/reference/background") == API
    assert mirror(api, "docs") == "docs/packages/api"
    assert mirror(api, "docs/steering") is None
    assert mirror(api, "guides") is None
    assert mirror(api, "docsx/steering") is None


def test_the_provider_is_registered() -> None:
    [entry] = [item for item in entry_points(group="devkit.context_documents") if item.name == "docs"]
    assert entry.load() is provide


# --- end to end: a monorepo project synchronized with the docs bundle (AC-09) ---


def _devkit(root: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("DEVKIT_")}
    return subprocess.run(
        [sys.executable, "-m", "devkit_dist", *args],
        text=True,
        capture_output=True,
        env=env,
        check=False,
        cwd=cwd or root,
    )


def _steering(title: str, summary: str) -> str:
    return f"---\ntitle: {title}\nsummary: {summary}\n---\n# Body\n"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "mono"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / ".devkit").mkdir()
    (root / ".devkit/config.toml").write_text(CONFIG)
    result = _devkit(root, "sync", "-w", str(root))
    assert result.returncode == 0, result.stdout + result.stderr
    for directory in ("docs/reference/background", API, WEB, "packages/api", "apps/web"):
        (root / directory).mkdir(parents=True, exist_ok=True)
    for directory in ("docs/reference/background", API, WEB):
        # RULE-steering-documents defaults: max_files 10, max_summary_length 300
        # Fill all ten slots to their limits, including the glossary installed by core.
        topics = [root / directory / f"topic-{number}.md" for number in range(10)]
        if directory == "docs/reference/background":
            topics[-1] = root / directory / "glossary.md"
            assert topics[-1].is_file()
        for topic in topics:
            topic.write_text(_steering("t" * 60, "s" * 300))
        (root / directory / "README.md").write_text("# Steering\n")
    return root


def _context(root: Path, *args: str, cwd: Path | None = None) -> dict[str, object]:
    result = _devkit(root, "get-context", "docs", *args, cwd=cwd)
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout)


def _names(context: dict[str, object], prefix: Path) -> list[str]:
    documents = context["documents"]
    assert isinstance(documents, list)
    return [str(Path(item["path"]).relative_to(prefix)) for item in documents]


def _bounded(context: dict[str, object], namespaces: int) -> None:
    documents = context["documents"]
    elsewhere = context["documents_elsewhere"]
    assert isinstance(documents, list) and isinstance(elsewhere, list)
    size = len(json.dumps(documents).encode()) - sum(len(json.dumps(item["path"])) for item in documents)
    assert size <= 2 * 4096, size
    assert len(elsewhere) <= namespaces


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_a_package_directory_and_for_list_that_package_beside_the_root(project: Path) -> None:
    from_package = _context(project, cwd=project / "packages/api")
    with_for = _context(project, "--for", "packages/api")
    assert from_package["documents"] == with_for["documents"]
    assert from_package["documents_elsewhere"] == with_for["documents_elsewhere"]
    names = _names(from_package, project)
    assert names[:10] == sorted(f"{API}/topic-{n}.md" for n in range(10))
    assert names[10:] == GLOBAL_DOCUMENTS
    assert not any(name.startswith(WEB) for name in names)
    assert from_package["documents_elsewhere"] == [{"path": str(project / WEB), "files": 10}]
    assert from_package["notices"] == []
    _bounded(from_package, 2)


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_the_root_lists_the_global_directory_and_names_every_namespace(project: Path) -> None:
    context = _context(project)
    assert _names(context, project) == GLOBAL_DOCUMENTS
    assert context["documents_elsewhere"] == [
        {"path": str(project / API), "files": 10},
        {"path": str(project / WEB), "files": 10},
    ]
    _bounded(context, 2)


def test_a_malformed_registry_degrades_to_the_root_directory_with_a_warning(project: Path) -> None:
    (project / ".devkit/config.toml").write_text('[[tool.docs.namespaces]]\nname = "global"\npath = "x"\n')
    result = _devkit(project, "get-context", "docs", cwd=project / "packages/api")
    assert result.returncode == 0, result.stdout + result.stderr
    context = json.loads(result.stdout)
    assert _names(context, project) == GLOBAL_DOCUMENTS
    assert context["documents_elsewhere"] == []
    [notice] = context["notices"]
    assert notice["code"] == "CONTEXT_DOCUMENTS_EXTENSION_FAILED"
    assert result.stderr == ""  # JSON-only command: the one object carries the advisory (ARCH-08-1)
    assert _devkit(project, "get-context", "docs", "--strict", cwd=project / "packages/api").returncode == 1


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_optional_namespace_registers_are_listed_with_global_registers(project: Path) -> None:
    for directory in ("docs/reference/background", API, WEB):
        for name in ("glossary.md", "ux-objects.md"):
            (project / directory / name).write_text(_steering(name, "Read before choosing vocabulary."))
        (project / directory / "glossary.yaml").write_text("terms: []\n")
    context = _context(project, "--for", "packages/api")
    names = _names(context, project)
    assert "docs/reference/background/glossary.md" in names and f"{API}/glossary.md" in names
    assert "docs/reference/background/ux-objects.md" in names and f"{API}/ux-objects.md" in names
    assert not any(name.startswith(WEB) or name.endswith(".yaml") for name in names)


def test_background_is_selected_at_each_root(monorepo: Path, write: Write) -> None:
    directory = "docs/reference/background"
    check_docs_root(monorepo / "docs")
    write("docs/steering/custom.md", "prior")
    write("docs/packages/api/reference/background/new.md", "grouped")
    write("docs/packages/web/steering/other.md", "prior")
    assert provide(monorepo, monorepo / "packages/api", directory) == (
        [API],
        [WEB],
    )
    write("docs/reference/background/other.md", "grouped")
    assert provide(monorepo, monorepo, directory) == ([], [API, WEB])


def test_background_without_registry(workspace: Path, write: Write) -> None:
    write("docs/steering/custom.md", "prior")
    assert provide(workspace, workspace, "docs/reference/background") == ([], [])


def test_old_files_are_ignored_in_strict_context(project: Path) -> None:
    previous = project / "docs/steering"
    previous.mkdir()
    (previous / "other.md").write_text(_steering("Other", "Prior"))
    context = _context(project, "--strict")
    assert not context["notices"]
    assert _names(context, project) == GLOBAL_DOCUMENTS


def test_mixed_index_ignores_old_files_even_with_matching_ids(workspace: Path, write: Write) -> None:
    from devkit_docs.features.documents import DocumentIndex

    old = "docs/packages/web/steering/custom.md"
    new = "docs/packages/web/behavior/capabilities/a/CAP-A-test.md"
    write(old, "---\nid: CAP-A-test\n---\n")
    write(new, "---\nid: CAP-A-test\n---\n")
    write("docs/reference/background/note.md", "A global note.")
    index = DocumentIndex.load(workspace)
    assert index.resolve("CAP-A-test").path == new
    assert not index.problems


def test_package_root_does_not_follow_a_symlinked_parent(workspace: Path) -> None:
    package_dir = workspace / "docs/packages"
    package_dir.parent.mkdir(exist_ok=True)
    package_dir.symlink_to(workspace, target_is_directory=True)
    with pytest.raises(ConfigError, match="Unsafe document path"):
        check_docs_root(package_dir / "web")


@pytest.mark.parametrize("path", ["docs/steering/glossary.yaml", "docs/materials/baseline.raw"])
def test_mixed_layout_nonindexed_paths_never_need_contents(workspace: Path, write: Write, path: str) -> None:
    from devkit_docs.features.documents import DocumentIndex

    current = "docs/behavior/capabilities/a/CAP-A-test.md"
    old = write(path, "legacy")
    new = write(current, "---\nid: CAP-A-test\n---\n")

    def read(file: Path) -> str:
        assert file == new
        return file.read_text()

    for files in (None, [new, old]):
        index = DocumentIndex.load(workspace, files=files, read=read)
        assert index.resolve("CAP-A-test").path == current
        assert not index.problems


@pytest.mark.parametrize("package", [False, True])
def test_project_goals_leave_background_and_hints_intact(monorepo: Path, package: bool) -> None:
    runner = CliRunner()
    sync = runner.invoke(devkit_cli, ["sync", "-w", str(monorepo)])
    assert sync.exit_code == 0, sync.output
    for directory in ("docs/reference/background", API, WEB):
        (monorepo / directory / "term.md").write_text(_steering("Term", "Check the name."))
    command = ["get-context", "docs", "-w", str(monorepo)]
    if package:
        command.extend(["--for", str(monorepo / "packages/api")])
    original = runner.invoke(devkit_cli, command)
    assert original.exit_code == 0, original.output
    before = json.loads(original.output)
    expected = ["docs/reference/background/glossary.md", "docs/reference/background/term.md"]
    if package:
        expected.insert(0, f"{API}/term.md")
    assert _names(before, monorepo) == expected
    assert len(before["documents_elsewhere"]) == (1 if package else 2)
    for root in ("docs", "docs/packages/api"):
        directory = monorepo / root / "direction/steering"
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "access.md").write_text("Keep checkout usable with a keyboard.")
        (directory / "price.md").write_text(_steering("Price", "Show fees before payment."))
    after = runner.invoke(devkit_cli, command)
    assert after.exit_code == 0, after.output
    assert json.loads(after.output) == before
    _bounded(before, 2)
