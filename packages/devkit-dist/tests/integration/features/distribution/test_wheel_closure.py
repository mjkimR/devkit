"""Fake and real workspaces prove the wheel helper's runtime dependency closure (SPEC-feedback-followups AC-04)."""

from __future__ import annotations

from pathlib import Path

import pytest
from distsupport.wheels import workspace_closure

ROOT = Path(__file__).resolve().parents[6]


def member(root: Path, directory: str, name: str, *dependencies: str, extra: str = "") -> None:
    path = root / directory
    path.mkdir(parents=True)
    listed = ", ".join(f'"{item}"' for item in dependencies)
    (path / "pyproject.toml").write_text(f'[project]\nname = "{name}"\ndependencies = [{listed}]\n{extra}')


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    (tmp_path / "pyproject.toml").write_text('[tool.uv.workspace]\nmembers = ["packages/*", "tools/*"]\n')
    member(
        tmp_path,
        "packages/app",
        "app",
        "Lib_Core==1.0",
        "plugin; python_version >= '3.8'",
        "requests>=2",
        extra='[project.optional-dependencies]\nviewer = ["viewer"]\n[dependency-groups]\ndev = ["viewer"]\n',
    )
    member(tmp_path, "packages/lib-core", "lib.core", "base")
    member(tmp_path, "packages/plugin", "plugin", "base", "app")  # Cycle back to app.
    member(tmp_path, "packages/base", "base")
    member(tmp_path, "packages/viewer", "viewer")
    member(tmp_path, "tools/cli", "cli", "base")
    (tmp_path / "packages/notes").mkdir()  # A directory without a manifest is not a member.
    return tmp_path


def test_closure_follows_runtime_members_breadth_first_once(workspace: Path) -> None:
    # Names normalize per PEP 503, markers are ignored, the cycle terminates and the PyPI requirement is skipped;
    # optional extras and dependency groups are not followed.
    assert workspace_closure(workspace, ["packages/app"]) == [
        "packages/app",
        "packages/lib-core",
        "packages/plugin",
        "packages/base",
    ]


def test_requested_projects_lead_in_given_order(workspace: Path) -> None:
    assert workspace_closure(workspace, ["tools/cli", "packages/base", "packages/plugin", "tools/cli"]) == [
        "tools/cli",
        "packages/base",
        "packages/plugin",
        "packages/app",
        "packages/lib-core",
    ]


def test_excluded_member_is_omitted_and_not_followed(workspace: Path) -> None:
    assert workspace_closure(workspace, ["packages/app"], exclude=["packages/lib-core"]) == [
        "packages/app",
        "packages/plugin",
        "packages/base",
    ]
    assert workspace_closure(workspace, ["packages/app"], exclude=["packages/plugin"]) == [
        "packages/app",
        "packages/lib-core",
        "packages/base",
    ]


@pytest.mark.parametrize(
    ("projects", "exclude"),
    [(["packages/missing"], []), (["packages/app"], ["packages/notes"]), (["app"], [])],
)
def test_unknown_member_directory_raises(workspace: Path, projects: list[str], exclude: list[str]) -> None:
    with pytest.raises(ValueError, match="not workspace members"):
        workspace_closure(workspace, projects, exclude=exclude)


def test_real_workspace_closure_supplies_pinned_members() -> None:
    catalog = workspace_closure(ROOT, ["bundles/devkit-catalog"])
    assert catalog == ["bundles/devkit-catalog", "bundles/devkit-essential"]
    docs = workspace_closure(ROOT, ["packages/devkit-docs"])
    assert docs[0] == "packages/devkit-docs"
    assert {"bundles/devkit-essential", "packages/devkit-agt", "packages/devkit-dist", "libs/devkit-cli"} <= set(docs)
    assert "packages/devkit-development" not in docs
