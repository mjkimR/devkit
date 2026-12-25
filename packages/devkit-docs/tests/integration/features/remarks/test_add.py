"""``devkit docs remarks add``: one remark file per call, its docs root, and every refusal writing nothing
(``SPEC-volatile-remarks-store`` AC-01 to AC-03)."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_core.base.errors import LockHeldError
from devkit_core.core.frontmatter import parse
from devkit_core.core.locks import file_lock
from devkit_dist.cli import cli as devkit_cli

from devkit_docs.features.remarks.models.remark import REMARK_ID
from devkit_docs.features.remarks.repositories.store import LOCK, DocsRoot, Scan
from devkit_docs.features.remarks.usecases import add, renew

CONTRACT = "CAP-DOCS-volatile-remarks"
NAMESPACE_CONFIG = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'
ADDED = re.compile(r"^\[REMARK_ADDED: (?P<id>\S+) area=(?P<area>\S+) path=(?P<path>\S+)\]$")
BASE = ("add", "alpha", "--kind", "unverified", "--target", "CAP-X-alpha", "--slug", "win-runner", "--body")


def _files(root: Path, under: str = "docs") -> set[str]:
    return {path.relative_to(root).as_posix() for path in (root / under).rglob("*") if path.is_file()}


@pytest.mark.contract(
    f"{CONTRACT}#add",
    f"{CONTRACT}#remark-location",
    f"{CONTRACT}#remark-identity",
    f"{CONTRACT}#remark-fields",
    f"{CONTRACT}#remark-writes",
)
def test_add_writes_one_remark_file(project: Path, docs: Callable[..., Result], digest: Callable[[str], str]) -> None:
    before = _files(project)
    result = docs(*BASE, "Not run on Windows.", "--anchor", "src/a.py")
    assert result.exit_code == 0, result.output
    match = ADDED.match(result.stdout.strip())
    assert match is not None and match["area"] == "alpha"
    remark_id = match["id"]
    assert REMARK_ID.fullmatch(remark_id) and remark_id.endswith("-win-runner")
    assert match["path"] == f"docs/remarks/alpha/{remark_id}.md"
    assert _files(project) - before == {match["path"]}
    text = (project / match["path"]).read_text(encoding="utf-8")
    parsed = parse(text)
    assert parsed.data is not None
    assert list(parsed.data) == ["kind", "targets", "anchors", "renewals", "created_at"]
    assert parsed.data["kind"] == "unverified" and parsed.data["targets"] == ["CAP-X-alpha"]
    assert parsed.data["anchors"] == [{"path": "src/a.py", "digest": digest("print('a')\n")}]
    assert parsed.data["renewals"] == 0 and "id" not in parsed.data
    assert parsed.body == "Not run on Windows.\n"
    assert (project / ".devkit/transient/docs/remarks.lock").is_file()


def test_add_json_and_optional_fields(project: Path, docs: Callable[..., Result], doc: Callable[..., str]) -> None:
    (project / "docs/issues").mkdir(parents=True)
    (project / "docs/issues/FB-x.md").write_text(doc("FB-x"), encoding="utf-8")
    result = docs(
        *BASE,
        "Body.",
        "--tracked-by",
        "FB-x",
        "--valid-while",
        "the runner is pinned",
        "--format",
        "json",
    )
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert list(data) == ["id", "area", "path", "notices"]
    text = (project / data["path"]).read_text(encoding="utf-8")
    keys = [line.split(":", 1)[0] for line in text.split("---\n")[1].splitlines() if not line.startswith(" ")]
    assert keys == ["kind", "targets", "anchors", "valid_while", "tracked_by", "renewals", "created_at"]
    assert "anchors: []" in text


@pytest.mark.contract(f"{CONTRACT}#remark-docs-root")
def test_add_chooses_the_docs_root(
    project: Path, docs: Callable[..., Result], doc: Callable[..., str], digest: Callable[[str], str]
) -> None:
    (project / ".devkit/config.toml").write_text(NAMESPACE_CONFIG, encoding="utf-8")
    beta = project / "docs/packages/pkg/behavior/capabilities/y/CAP-Y-beta.md"
    beta.parent.mkdir(parents=True)
    beta.write_text(doc("CAP-Y-beta", area="beta"), encoding="utf-8")
    both = project / "docs/packages/pkg/behavior/capabilities/y/CAP-Y-alpha.md"
    both.write_text(doc("CAP-Y-alpha", area="alpha"), encoding="utf-8")

    def added(*args: str) -> str:
        result = docs("add", *args, "--kind", "caveat", "--target", "CAP-Y-beta", "--body", "B.")
        assert result.exit_code == 0, result.output
        match = ADDED.match(result.stdout.strip())
        assert match is not None
        return match["path"]

    assert added("beta", "--slug", "one").startswith("docs/packages/pkg/remarks/beta/")
    assert added("beta", "--slug", "two", "--namespace", "global").startswith("docs/remarks/beta/")
    assert added("Alpha", "--slug", "three").startswith("docs/remarks/alpha/")
    assert added("alpha", "--slug", "four", "--namespace", "pkg").startswith("docs/packages/pkg/remarks/alpha/")


def test_add_refuses_an_unknown_namespace(project: Path, docs: Callable[..., Result]) -> None:
    result = docs(*BASE, "B.", "--namespace", "nope")
    assert result.exit_code == 2 and "--namespace nope" in result.output
    assert not (project / "docs/remarks").exists()


@pytest.mark.contract(f"{CONTRACT}#write-validation")
def test_add_refuses_an_unknown_area_first(project: Path, docs: Callable[..., Result]) -> None:
    result = docs("add", "gamma", "--kind", "nope", "--target", "CAP-X-none", "--slug", "BAD", "--body", "B.")
    assert result.exit_code == 2
    assert "DOCS_AREA_UNKNOWN" in result.output and "REMARK_INPUT_INVALID" not in result.output
    assert "alpha" in result.output
    assert not (project / "docs/remarks").exists()


@pytest.mark.contract(f"{CONTRACT}#write-validation", f"{CONTRACT}#anchor-digests")
def test_add_names_every_failing_input_and_writes_nothing(
    project: Path, docs: Callable[..., Result], remark: Callable[..., Path], tmp_path_factory: pytest.TempPathFactory
) -> None:
    remark("docs/packages/pkg/remarks/alpha/20261201T000000Z-0000000a-taken.md")
    (project / ".devkit/config.toml").write_text(NAMESPACE_CONFIG, encoding="utf-8")
    outside = tmp_path_factory.mktemp("outside") / "secret.txt"
    outside.write_text("x", encoding="utf-8")
    os.symlink(outside, project / "src/escape.py")
    (project / ".git").mkdir()
    (project / ".git/config").write_text("x", encoding="utf-8")
    (project / ".devkit/transient").mkdir()
    (project / ".devkit/transient/t.txt").write_text("x", encoding="utf-8")
    (project / ".env.local").write_text("x", encoding="utf-8")
    before = _files(project)
    result = docs(
        "add",
        "alpha",
        "--kind",
        "nope",
        "--target",
        "CAP-X-alpha",
        "--target",
        "CAP-X-missing",
        "--target",
        "CAP-X-alpha#no-rule",
        "--tracked-by",
        "FB-missing",
        "--slug",
        "taken",
        "--valid-while",
        "a\nb",
        "--body",
        "B.",
        "--anchor",
        "src/missing.py",
        "--anchor",
        "src",
        "--anchor",
        "src/escape.py",
        "--anchor",
        ".git/config",
        "--anchor",
        ".devkit/transient/t.txt",
        "--anchor",
        ".env.local",
        "--format",
        "json",
    )
    assert result.exit_code == 2, result.output
    error = json.loads(result.stdout)
    error = error.get("error", error)
    assert error["code"] == "REMARK_INPUT_INVALID"
    named = error["advisory"]["target_files"]
    assert named == [
        "--kind nope",
        "--target CAP-X-missing",
        "--target CAP-X-alpha#no-rule",
        "--tracked-by FB-missing",
        "--slug taken",
        "--valid-while",
        "--anchor src/missing.py",
        "--anchor src",
        "--anchor src/escape.py",
        "--anchor .git/config",
        "--anchor .devkit/transient/t.txt",
        "--anchor .env.local",
    ]
    assert _files(project) == before


def test_add_refuses_a_malformed_slug_and_an_area_without_a_directory(
    project: Path, docs: Callable[..., Result], doc: Callable[..., str]
) -> None:
    (project / "docs/behavior/capabilities/x/CAP-X-odd.md").write_text(doc("CAP-X-odd", area="a/b"), encoding="utf-8")
    result = docs("add", "a/b", "--kind", "caveat", "--target", "CAP-X-alpha", "--slug", "Bad_slug", "--body", "B.")
    assert result.exit_code == 2 and "REMARK_INPUT_INVALID" in result.output
    assert "--slug Bad_slug" in result.output and "single path segment" in result.output
    assert not (project / "docs/remarks").exists()


@pytest.mark.contract(f"{CONTRACT}#write-validation")
def test_add_accepts_unresolved_body_ids_and_dot_directory_anchors(project: Path, docs: Callable[..., Result]) -> None:
    (project / ".github/workflows").mkdir(parents=True)
    (project / ".github/workflows/ci.yml").write_text("on: push\n", encoding="utf-8")
    result = docs(*BASE, "See `CAP-X-nowhere` and `CAP-X-alpha#none`.", "--anchor", ".github/workflows/ci.yml")
    assert result.exit_code == 0, result.output


def test_add_works_without_git(project: Path, docs: Callable[..., Result]) -> None:
    assert not (project / ".git").exists()
    result = docs(*BASE, "No Git here.")
    assert result.exit_code == 0, result.output


def _refused_inputs(result: Result) -> list[str]:
    assert result.exit_code == 2, result.output
    error = json.loads(result.stdout)
    error = error.get("error", error)
    assert error["code"] == "REMARK_INPUT_INVALID"
    return error["advisory"]["target_files"]


@pytest.mark.contract(f"{CONTRACT}#write-validation")
def test_add_refuses_anchors_case_folded_linked_or_holding_control_characters(
    project: Path, docs: Callable[..., Result]
) -> None:
    (project / ".git").mkdir()
    (project / ".git/config").write_text("x", encoding="utf-8")
    (project / ".env").write_text("SECRET=1\n", encoding="utf-8")
    (project / ".GIT").mkdir(exist_ok=True)
    (project / ".GIT/config").write_text("x", encoding="utf-8")
    (project / ".ENV").write_text("SECRET=1\n", encoding="utf-8")
    os.symlink("../.git/config", project / "src/cfg")
    os.symlink("../.env", project / "src/e")
    anchors = [".GIT/config", ".ENV", ".Devkit/Transient/t.txt", "src/cfg", "src/e", "src/a\0.py", "src/\x7fa.py"]
    before = _files(project)
    result = docs(*BASE, "B.", *(arg for anchor in anchors for arg in ("--anchor", anchor)), "--format", "json")
    assert _refused_inputs(result) == [f"--anchor {anchor}" for anchor in anchors]
    assert "control character" in result.stdout and "resolves to .git/config" in result.stdout
    assert _files(project) == before


@pytest.mark.contract(f"{CONTRACT}#remark-writes")
@pytest.mark.parametrize("linked", ["docs/remarks", "docs/remarks/alpha"])
def test_add_refuses_a_linked_remarks_or_area_directory(
    project: Path, docs: Callable[..., Result], tmp_path_factory: pytest.TempPathFactory, linked: str
) -> None:
    outside = tmp_path_factory.mktemp("outside")
    (project / linked).parent.mkdir(parents=True, exist_ok=True)
    os.symlink(outside, project / linked)
    assert _refused_inputs(docs(*BASE, "B.", "--format", "json")) == [linked]
    assert list(outside.iterdir()) == []


def test_add_refuses_an_area_path_that_is_a_file(project: Path, docs: Callable[..., Result]) -> None:
    (project / "docs/remarks").mkdir(parents=True)
    (project / "docs/remarks/alpha").write_text("x", encoding="utf-8")
    result = docs(*BASE, "B.", "--format", "json")
    assert _refused_inputs(result) == ["docs/remarks/alpha"] and "not a directory" in result.stdout


def test_add_refuses_an_area_directory_differing_in_case(project: Path, docs: Callable[..., Result]) -> None:
    (project / "docs/remarks/Alpha").mkdir(parents=True)
    if not (project / "docs/remarks/alpha").exists():
        pytest.skip("case-sensitive file system: docs/remarks/alpha is a separate directory")
    result = docs(*BASE, "B.", "--format", "json")
    assert _refused_inputs(result) == ["docs/remarks/Alpha"] and "differs in case" in result.stdout
    assert list((project / "docs/remarks/Alpha").iterdir()) == []


def test_add_accepts_an_absolute_anchor_through_a_linked_workspace_root(
    project: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    link = tmp_path_factory.mktemp("links") / "ws"
    os.symlink(project, link)
    result = CliRunner().invoke(
        devkit_cli, ["docs", "remarks", *BASE, "B.", "--anchor", str(link / "src/a.py"), "-w", str(link)]
    )
    assert result.exit_code == 0, result.output
    match = ADDED.match(result.stdout.strip())
    assert match is not None
    data = parse((project / match["path"]).read_text(encoding="utf-8")).data
    assert data is not None and [anchor["path"] for anchor in data["anchors"]] == ["src/a.py"]


@pytest.mark.contract(f"{CONTRACT}#write-validation")
def test_add_accepts_a_setext_heading_body(project: Path, docs: Callable[..., Result]) -> None:
    result = docs(*BASE, "Heading\n=======\nText.")
    assert result.exit_code == 0, result.output
    listed = docs("list", strict=True)
    assert listed.exit_code == 0 and "REMARK_INVALID" not in listed.output
    assert docs(*BASE[:-2], "other", "--body", "<<<<<<< HEAD\nA.\n=======\nB.\n").exit_code == 2


@pytest.mark.contract(f"{CONTRACT}#remark-writes")
def test_add_and_renew_validate_while_holding_the_lock(
    project: Path, docs: Callable[..., Result], monkeypatch: pytest.MonkeyPatch
) -> None:
    held: list[bool] = []
    original = add.scan

    def checked(root: Path, roots: list[DocsRoot]) -> Scan:
        try:
            with file_lock(root / LOCK, timeout=0):
                held.append(False)
        except LockHeldError:
            held.append(True)
        return original(root, roots)

    monkeypatch.setattr(add, "scan", checked)
    monkeypatch.setattr(renew, "scan", checked)
    added = docs(*BASE, "B.")
    assert added.exit_code == 0, added.output
    match = ADDED.match(added.stdout.strip())
    assert match is not None
    assert docs("renew", match["id"]).exit_code == 0
    assert held == [True, True]
