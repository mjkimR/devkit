"""CLI authoring validates roadmap metadata before writes and handoff preserves origins."""

import inspect
import json
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_core.core import ArgumentError
from devkit_core.core.frontmatter import parse
from devkit_dist.base.errors import ConfigError
from devkit_dist.cli import cli
from spec_support.proposals import TODAY, accept

from devkit_spec.base.errors import ProposalInPlanningError
from devkit_spec.features.proposals import CreateProposalUseCase, create_spec, handoff_proposal


def milestone(root: Path) -> None:
    path = root / "docs/work/roadmap/MS-foundation.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\nid: MS-foundation\nstatus: planned\n---\n")


def register_api(root: Path) -> None:
    """Register namespace ``api`` at ``services/api`` and create that source directory."""
    (root / ".devkit/config.toml").write_text('[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n')
    (root / "services/api").mkdir(parents=True)


def namespace_milestone(root: Path, location: str, status: str) -> Path:
    path = root / location / "MS-api-launch.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\nid: MS-api-launch\nstatus: {status}\n---\n")
    return path


def new_member(workspace: Path, milestone_id: str) -> Result:
    return CliRunner().invoke(
        cli, ["spec", "proposal", "new", "member", "--milestone", milestone_id, "-w", str(workspace)]
    )


@pytest.mark.parametrize("value", ["Phase 1", "MS-missing", "", "PROP-parent"])
def test_invalid_milestone_never_creates_bundle(workspace: Path, value: str) -> None:
    with pytest.raises(ArgumentError):
        CreateProposalUseCase().execute(workspace, "child", milestone=value)
    assert "milestone" not in inspect.signature(create_spec).parameters
    assert not (workspace / "docs/work/proposals/PROP-child").exists()
    assert not (workspace / "specs").exists()


@pytest.mark.contract("CAP-DLV-spec-bundles#optional-fields")
def test_cli_and_handoff_preserve_provenance(workspace: Path) -> None:
    milestone(workspace)
    CreateProposalUseCase().execute(workspace, "parent")
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "spec",
            "proposal",
            "new",
            "child",
            "--milestone",
            "MS-foundation",
            "--decomposed-from",
            "PROP-parent",
            "-w",
            str(workspace),
        ],
    )
    assert result.exit_code == 0, result.output
    anchor = workspace / "docs/work/proposals/PROP-child/proposal.md"
    accept(anchor, "\nsupersedes: PROP-retired")
    handed = handoff_proposal(workspace, "child", today=TODAY)
    data = parse((workspace / handed.dir / "spec.md").read_text()).data
    assert data is not None
    assert {key: data[key] for key in ("decomposed_from", "supersedes")} == {
        "decomposed_from": "PROP-parent",
        "supersedes": "PROP-retired",
    }
    assert "milestone" not in data
    created = runner.invoke(cli, ["spec", "new", "independent", "--milestone", "MS-foundation", "-w", str(workspace)])
    assert created.exit_code == 2
    assert "No such option '--milestone'" in created.output


@pytest.mark.parametrize("value", ["PROP-parent", " PROP-parent:", "PROP-Parent", "PROP-parent.md"])
def test_decomposition_records_the_normalized_parent_id(workspace: Path, value: str) -> None:
    CreateProposalUseCase().execute(workspace, "parent")
    created = CreateProposalUseCase().execute(workspace, "child", decomposed_from=value)
    data = parse((workspace / created.path).read_text()).data
    assert data is not None and data["decomposed_from"] == "PROP-parent"


@pytest.mark.parametrize("value", ["PROP-child:", "PROP-Child"])
def test_decomposition_rejects_the_proposal_itself_in_any_spelling(workspace: Path, value: str) -> None:
    with pytest.raises(ArgumentError):
        CreateProposalUseCase().execute(workspace, "child", decomposed_from=value)


def test_decomposition_rejects_noneditable_parent(workspace: Path) -> None:
    parent = workspace / CreateProposalUseCase().execute(workspace, "parent").path
    accept(parent)
    with pytest.raises(ProposalInPlanningError):
        CreateProposalUseCase().execute(workspace, "child", decomposed_from="PROP-parent")
    assert not (workspace / "docs/work/proposals/PROP-child").exists()


def test_decomposition_rejects_planning_branch(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "parent")
    subprocess.run(["git", "init", "-q", str(workspace)], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(workspace),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "commit",
            "--allow-empty",
            "-qm",
            "init",
        ],
        check=True,
    )
    subprocess.run(["git", "-C", str(workspace), "branch", "plan-parent"], check=True)
    with pytest.raises(ProposalInPlanningError):
        CreateProposalUseCase().execute(workspace, "child", decomposed_from="PROP-parent")


@pytest.mark.parametrize("status", ["done", "dropped", "active", "planned"])
@pytest.mark.parametrize("alias", [False, True])
def test_milestone_membership_notices_preserve_milestone(workspace: Path, status: str, alias: bool) -> None:
    milestone(workspace)
    path = workspace / (
        "docs/_archive/work/roadmap/MS-foundation.md"
        if status in {"done", "dropped"}
        else "docs/work/roadmap/MS-foundation.md"
    )
    if status in {"done", "dropped"}:
        (workspace / "docs/work/roadmap/MS-foundation.md").unlink()
        path.parent.mkdir(parents=True)
    path.write_text(
        f"---\nid: MS-foundation\naliases: [MS-old]\nstatus: {status}\n"
        "scope_confirmed: true\ndecomposition_confirmed: true\n---\n"
    )
    before = path.read_bytes()
    result = CreateProposalUseCase().execute(workspace, "member", milestone="MS-old" if alias else "MS-foundation")
    data = parse((workspace / result.path).read_text()).data
    assert data is not None and data["milestone"] == "MS-foundation"
    assert path.read_bytes() == before
    notices = [notice.to_dict() for notice in result.notices if notice.code == "SPEC_PROPOSAL_MILESTONE_INACTIVE"]
    assert len(notices) == (1 if status in {"done", "dropped"} else 0)
    if notices:
        assert notices[0]["level"] == "NOTICE"
        assert "MS-foundation" in notices[0]["message"] and status in notices[0]["message"]
        assert "membership" in notices[0]["advisory"]["fix"]


@pytest.mark.parametrize("format", ["text", "json"])
@pytest.mark.parametrize("status", ["done", "dropped"])
def test_inactive_milestone_cli_notice_is_nonblocking_under_strict(workspace: Path, format: str, status: str) -> None:
    milestone(workspace)
    path = workspace / (
        "docs/_archive/work/roadmap/MS-foundation.md"
        if status in {"done", "dropped"}
        else "docs/work/roadmap/MS-foundation.md"
    )
    if status in {"done", "dropped"}:
        (workspace / "docs/work/roadmap/MS-foundation.md").unlink()
        path.parent.mkdir(parents=True)
    path.write_text(f"---\nid: MS-foundation\nstatus: {status}\n---\n")
    result = CliRunner().invoke(
        cli,
        [
            "spec",
            "proposal",
            "new",
            "member",
            "--milestone",
            "MS-foundation",
            "--strict",
            "--format",
            format,
            "-w",
            str(workspace),
        ],
    )
    assert result.exit_code == 0, result.output
    if format == "json":
        payload = json.loads(result.stdout)
        notices = [notice["advisory"] for notice in payload["notices"]]
        assert any(
            notice["code"] == "SPEC_PROPOSAL_MILESTONE_INACTIVE" and notice["level"] == "NOTICE" for notice in notices
        )
    else:
        assert "SPEC_PROPOSAL_MILESTONE_INACTIVE" in result.stderr and "[NOTICE]" in result.stderr


@pytest.mark.parametrize(
    ("location", "status"),
    [
        ("docs/work/roadmap", "done"),
        ("docs/work/roadmap/_archive", "active"),
        ("docs/_archive/work/roadmap", "planned"),
        ("docs/work/roadmap/nested", "done"),
        ("docs/work/roadmap/_archive/year", "dropped"),
        ("docs/_archive/work/roadmap/year", "dropped"),
        ("docs/packages/api/work/roadmap", "done"),
        ("docs/packages/api/work/roadmap/_archive", "active"),
        ("docs/packages/api/_archive/work/roadmap", "active"),
        ("docs/packages/web/work/roadmap", "active"),
        ("docs/packages/web/_archive/work/roadmap", "done"),
    ],
)
def test_invalid_milestone_placement_never_writes(workspace: Path, location: str, status: str) -> None:
    register_api(workspace)
    path = workspace / location / "MS-foundation.md"
    path.parent.mkdir(parents=True)
    path.write_text(f"---\nid: MS-foundation\nstatus: {status}\n---\n")
    if location.startswith("docs/work/roadmap/_archive"):
        with pytest.raises(ConfigError, match="Old document path"):
            CreateProposalUseCase().execute(workspace, "member", milestone="MS-foundation")
        assert not (workspace / "docs/work/proposals").exists()
        return
    with pytest.raises(ArgumentError) as raised:
        CreateProposalUseCase().execute(workspace, "member", milestone="MS-foundation")
    assert "global or a namespace roadmap root" in str(raised.value)
    assert "docs list milestone --all-namespaces" in str(raised.value.advisory.fix)
    assert not (workspace / "docs/work/proposals").exists()


@pytest.mark.parametrize("from_package_dir", [False, True])
@pytest.mark.parametrize(
    ("milestone_id", "location"),
    [("MS-api-launch", "docs/packages/api/work/roadmap"), ("MS-foundation", "docs/work/roadmap")],
)
def test_namespace_milestone_accepted_at_either_root(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, from_package_dir: bool, milestone_id: str, location: str
) -> None:
    register_api(workspace)
    milestone(workspace)
    namespace_milestone(workspace, "docs/packages/api/work/roadmap", "active")
    path = workspace / location / f"{milestone_id}.md"
    before = path.read_bytes()
    if from_package_dir:
        monkeypatch.chdir(workspace / "services/api")
    result = new_member(workspace, milestone_id)
    assert result.exit_code == 0, result.output
    data = parse((workspace / "docs/work/proposals/PROP-member/proposal.md").read_text()).data
    assert data is not None and data["milestone"] == milestone_id
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    "archive", ["docs/packages/api/_archive/work/roadmap", "docs/packages/api/work/roadmap/_archive"]
)
@pytest.mark.parametrize("status", ["done", "dropped"])
def test_archived_namespace_milestone_notice_preserves_milestone(workspace: Path, status: str, archive: str) -> None:
    register_api(workspace)
    path = namespace_milestone(workspace, archive, status)
    before = path.read_bytes()
    if archive.endswith("/_archive"):
        with pytest.raises(ArgumentError):
            CreateProposalUseCase().execute(workspace, "member", milestone="MS-api-launch")
        assert path.read_bytes() == before and not (workspace / "docs/work/proposals").exists()
        target = workspace / "docs/packages/api/_archive/work/roadmap" / path.name
        target.parent.mkdir(parents=True)
        path = path.rename(target)
    result = CreateProposalUseCase().execute(workspace, "member", milestone="MS-api-launch")
    data = parse((workspace / result.path).read_text()).data
    assert data is not None and data["milestone"] == "MS-api-launch"
    assert path.read_bytes() == before
    notices = [notice.to_dict() for notice in result.notices if notice.code == "SPEC_PROPOSAL_MILESTONE_INACTIVE"]
    assert len(notices) == 1 and notices[0]["level"] == "NOTICE"
    assert "MS-api-launch" in notices[0]["message"] and status in notices[0]["message"]


@pytest.mark.parametrize(
    ("location", "status"),
    [
        ("docs/packages/api/work/roadmap", "done"),
        ("docs/packages/api/work/roadmap/_archive", "active"),
        ("docs/packages/api/_archive/work/roadmap", "planned"),
        ("docs/packages/web/work/roadmap", "active"),
    ],
)
def test_invalid_namespace_placement_fails_cli_before_writes(workspace: Path, location: str, status: str) -> None:
    register_api(workspace)
    namespace_milestone(workspace, location, status)
    result = new_member(workspace, "MS-api-launch")
    assert result.exit_code == 2, result.output
    assert "(ARGUMENT_INVALID)" in result.stderr
    assert "global or a namespace roadmap root" in result.stderr
    assert "docs list milestone --all-namespaces" in result.stderr
    assert not (workspace / "docs/work/proposals").exists()


def test_duplicate_milestone_identity_never_writes(workspace: Path) -> None:
    milestone(workspace)
    path = workspace / "docs/_archive/work/roadmap/MS-foundation.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\nid: MS-foundation\nstatus: done\n---\n")
    with pytest.raises(ArgumentError):
        CreateProposalUseCase().execute(workspace, "member", milestone="MS-foundation")
    assert not (workspace / "docs/work/proposals").exists()


@pytest.mark.parametrize("alias_owner", ["root", "archive"])
@pytest.mark.parametrize("status", ["done", "dropped"])
def test_alias_to_duplicate_canonical_milestone_never_writes(workspace: Path, alias_owner: str, status: str) -> None:
    for owner, directory, state in [
        ("root", "docs/work/roadmap", "active"),
        ("archive", "docs/_archive/work/roadmap", status),
    ]:
        path = workspace / directory / "MS-foundation.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        alias = "aliases: [MS-unique]\n" if owner == alias_owner else ""
        path.write_text(f"---\nid: MS-foundation\nstatus: {state}\n{alias}---\n")
    with pytest.raises(ArgumentError):
        CreateProposalUseCase().execute(workspace, "member", milestone="MS-unique")
    assert not (workspace / "docs/work/proposals").exists()


_GROUPED = {
    "docs/work/roadmap/MS-root-live.md": "active",
    "docs/_archive/work/roadmap/MS-root-done.md": "done",
    "docs/packages/pkg/work/roadmap/MS-pkg-live.md": "planned",
    "docs/packages/pkg/_archive/work/roadmap/MS-pkg-done.md": "done",
}


@pytest.mark.parametrize("path", list(_GROUPED))
@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_milestone_option_accepts_every_location(workspace: Path, path: str) -> None:
    (workspace / ".devkit/config.toml").write_text('[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n')
    for location, status in _GROUPED.items():
        target = workspace / location
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"---\nid: {target.stem}\nstatus: {status}\n---\n")
    before = (workspace / path).read_bytes()
    result = new_member(workspace, Path(path).stem)
    assert result.exit_code == 0, result.output
    data = parse((workspace / "docs/work/proposals/PROP-member/proposal.md").read_text()).data
    assert data is not None and data["milestone"] == Path(path).stem
    assert (workspace / path).read_bytes() == before


@pytest.mark.parametrize("status", ["Done", " DROPPED "])
@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_milestone_option_compares_the_status_as_the_rules_do(workspace: Path, status: str) -> None:
    target = workspace / "docs/_archive/work/roadmap/MS-old.md"
    target.parent.mkdir(parents=True)
    target.write_text(f"---\nid: MS-old\nstatus: {status}\n---\n")
    result = new_member(workspace, "MS-old")
    assert result.exit_code == 0, result.output
