"""``RULE-steering-documents``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
from devkit_agt.features.rules import Violation
from devkit_agt.features.rules.models.errors import RulesRunError
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)
COUNT = "docs/reference/background/ has 11 Markdown files; at most 10 are allowed"


def _found(violations: list[Violation]) -> list[tuple[str, int, str]]:
    return [(v.file, v.line, v.message) for v in violations if not v.fixed]


def _doc(title: str | None = "Product", summary: str | None = "Read before naming a feature.", body: str = "") -> str:
    lines = ["---"]
    if title is not None:
        lines.append(f"title: {title}")
    if summary is not None:
        lines.append(f"summary: {summary}")
    return "\n".join([*lines, "---", ""]) + body


def test_well_formed_files_pass(tmp_path: Path) -> None:
    files = {
        "docs/reference/background/glossary.md": _doc("Glossary", "Read before naming a concept.", "# Glossary\n"),
        "docs/reference/background/glossary.yaml": "terms: []\n",
        "docs/reference/background/README.md": "# Steering\n",
        "docs/reference/background/product.md": _doc(body="# Product\n"),
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.parametrize(
    ("path", "text", "expected"),
    [
        (
            "docs/reference/background/sub/a.md",
            _doc(),
            (1, "steering documents live directly in docs/reference/background/, not in sub/"),
        ),
        (
            "docs/reference/background/sub/README.md",
            "# x\n",
            (1, "steering documents live directly in docs/reference/background/, not in sub/"),
        ),
        (
            "docs/reference/background/notes.txt",
            "x\n",
            (1, "docs/reference/background/ holds only Markdown files and glossary.yaml"),
        ),
        (
            "docs/reference/background/other.yaml",
            "x: 1\n",
            (1, "docs/reference/background/ holds only Markdown files and glossary.yaml"),
        ),
        ("docs/reference/background/a.md", "---\nid: CAP-A-a\n" + _doc()[4:], (2, "steering documents carry no id")),
        ("docs/reference/background/a.md", _doc(title=None), (1, "steering document has no title")),
        ("docs/reference/background/a.md", _doc(title='""'), (2, "steering document has no title")),
        ("docs/reference/background/a.md", _doc(summary=None), (1, "steering document has no summary")),
        ("docs/reference/background/a.md", _doc(summary="[a]"), (3, "steering document has no summary")),
        (
            "docs/reference/background/a.md",
            _doc(summary="제품 소개"),
            (3, "summary must be English; it contains 제품소개"),
        ),
        ("docs/reference/background/a.md", _doc(summary="x" * 301), (3, "summary has 301 characters (300 at most)")),
        ("docs/reference/background/a.md", "---\ntitle: [\n---\n", (1, "steering document frontmatter is invalid")),
    ],
    ids=[
        "subdirectory",
        "subdirectory-readme",
        "other-file",
        "other-yaml",
        "id",
        "no-title",
        "empty-title",
        "no-summary",
        "non-string-summary",
        "foreign-summary",
        "long-summary",
        "invalid-frontmatter",
    ],
)
def test_shape_and_frontmatter_findings(tmp_path: Path, path: str, text: str, expected: tuple[int, str]) -> None:
    found = _found(check(RULE, tmp_path, {path: text}))
    assert len(found) == 1, found
    file, line, message = found[0]
    assert (file, line) == (path, expected[0]) and message.startswith(expected[1])


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_a_missing_title_and_summary_on_a_file_without_frontmatter(tmp_path: Path) -> None:
    assert _found(check(RULE, tmp_path, {"docs/reference/background/a.md": "# A\n"})) == [
        ("docs/reference/background/a.md", 1, "steering document has no title"),
        ("docs/reference/background/a.md", 1, "steering document has no summary"),
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#tuning")
def test_body_size_limit_and_setting(tmp_path: Path) -> None:
    exact = {"docs/reference/background/a.md": _doc(body="x" * 24576)}
    assert check(RULE, tmp_path / "exact", exact) == []
    over = {"docs/reference/background/a.md": _doc(body="x" * 24577)}
    assert _found(check(RULE, tmp_path / "over", over)) == [
        ("docs/reference/background/a.md", 5, "body has 24577 bytes; at most 24576 are allowed")
    ]
    assert check(RULE, tmp_path / "over", settings={"max_body_bytes": 30000}) == []


def _eleven() -> dict[str, str]:
    files = {f"docs/reference/background/topic-{number:02}.md": _doc() for number in range(11)}
    files["docs/reference/background/README.md"] = "# Steering\n"
    return files


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_file_count_limit_reports_each_file_beyond_it(tmp_path: Path) -> None:
    assert _found(check(RULE, tmp_path, _eleven())) == [("docs/reference/background/topic-10.md", 1, COUNT)]
    assert check(RULE, tmp_path, settings={"max_files": 11}) == []
    assert _found(check(RULE, tmp_path, targets=["docs/reference/background/topic-00.md"])) == [
        ("docs/reference/background/topic-10.md", 1, COUNT)
    ]


def test_nothing_is_reported_when_no_steering_file_is_targeted(tmp_path: Path) -> None:
    files = {**_eleven(), "docs/other.md": "# Other\n", "docs/reference/background/sub/a.md": "x\n"}
    assert check(RULE, tmp_path, files, targets=["docs/other.md"]) == []


def test_a_staged_commit_adding_the_eleventh_file_is_reported(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from devkit_agt.features.rules.repositories.workspace.snapshot import git_snapshot, materialize_snapshot

    root = tmp_path / "repo"
    (root / "docs/reference/background").mkdir(parents=True)

    # Neither these git calls nor those of `git_snapshot` follow an inherited GIT_* or find a repository above.
    for name in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.resolve()))

    def git(*args: str) -> None:
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)

    git("init", "-q")
    for number in range(1, 11):
        (root / f"docs/reference/background/topic-{number:02}.md").write_text(_doc())
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "ten")
    (root / "docs/reference/background/topic-00.md").write_text(_doc())  # sorts first
    git("add", "docs/reference/background/topic-00.md")
    snapshot = git_snapshot(root, staged=True)
    materialized = tmp_path / "snapshot"
    materialize_snapshot(snapshot, materialized)
    found = _found(check(RULE, materialized, targets=list(snapshot.changed)))
    assert found == [("docs/reference/background/topic-10.md", 1, COUNT)]


@pytest.mark.parametrize("name", ["max_files", "max_body_bytes", "max_summary_length"])
def test_a_non_positive_setting_is_a_settings_error(tmp_path: Path, name: str) -> None:
    with pytest.raises(RulesRunError, match=name):
        check(RULE, tmp_path, {"docs/reference/background/a.md": _doc()}, settings={name: 0})


def test_a_file_get_context_cannot_read_is_reported(tmp_path: Path) -> None:
    """What get-context lists with null values (a non-UTF-8 file, frontmatter closing after its 4096-byte read)."""
    (tmp_path / "docs/reference/background").mkdir(parents=True)
    (tmp_path / "docs/reference/background/a.md").write_bytes(_doc().encode() + b"# Caf\xe9\n")
    late = "---\ntitle: T\nsummary: S\nnotes: |\n" + "  line\n" * 700 + "---\n"
    (tmp_path / "docs/reference/background/b.md").write_text(late)
    assert _found(check(RULE, tmp_path)) == [
        ("docs/reference/background/a.md", 1, "steering document must be UTF-8"),
        (
            "docs/reference/background/b.md",
            1,
            f"frontmatter ends at byte {len(late)}; get-context reads only the first 4096 bytes",
        ),
    ]


NAMESPACE = "docs/packages/api/reference/background"
NAMESPACE_COUNT = f"{NAMESPACE}/ has 11 Markdown files; at most 10 are allowed"


def _namespaces(*names: str) -> str:
    """``.devkit/config.toml`` registering a namespace per name, with source path ``packages/<name>``."""
    return "".join(f'[[tool.docs.namespaces]]\nname = "{name}"\npath = "packages/{name}"\n\n' for name in names)


def test_a_registered_namespace_directory_holds_well_formed_files(tmp_path: Path) -> None:
    files = {
        ".devkit/config.toml": _namespaces("api"),
        f"{NAMESPACE}/README.md": "# Steering\n",
        f"{NAMESPACE}/product.md": _doc(body="# Product\n"),
        f"{NAMESPACE}/domain.md": _doc(title="도메인 개요", body="# Domain\n"),
    }
    assert check(RULE, tmp_path, files, targets=[f"{NAMESPACE}/product.md"]) == []
    assert check(RULE, tmp_path) == []


@pytest.mark.parametrize(
    ("name", "text", "expected"),
    [
        ("sub/a.md", _doc(), (1, f"steering documents live directly in {NAMESPACE}/, not in sub/")),
        ("notes.txt", "x\n", (1, f"{NAMESPACE}/ holds only Markdown files")),
        ("a.md", "---\nid: CAP-A-a\n" + _doc()[4:], (2, "steering documents carry no id")),
        ("a.md", _doc(title=None), (1, "steering document has no title")),
        ("a.md", _doc(summary=None), (1, "steering document has no summary")),
        ("a.md", _doc(summary="제품 소개"), (3, "summary must be English; it contains 제품소개")),
        ("a.md", _doc(body="x" * 24577), (5, "body has 24577 bytes; at most 24576 are allowed")),
    ],
    ids=["subdirectory", "other-file", "id", "no-title", "no-summary", "foreign-summary", "long-body"],
)
def test_namespace_findings_name_the_namespace_directory(
    tmp_path: Path, name: str, text: str, expected: tuple[int, str]
) -> None:
    path = f"{NAMESPACE}/{name}"
    files = {".devkit/config.toml": _namespaces("api"), path: text}
    found = _found(check(RULE, tmp_path, files, targets=[path]))
    assert len(found) == 1, found
    file, line, message = found[0]
    assert (file, line) == (path, expected[0]) and message.startswith(expected[1])


@pytest.mark.contract("CAP-DOCS-document-model#steering-documents")
def test_namespace_glossary_files_follow_the_root_contract(tmp_path: Path) -> None:
    files = {
        ".devkit/config.toml": _namespaces("api"),
        f"{NAMESPACE}/glossary.md": _doc("Glossary", "Read before naming a concept.", "# Glossary\n"),
        f"{NAMESPACE}/glossary.yaml": "terms: []\n",
        f"{NAMESPACE}/ux-objects.md": _doc("UX objects", "Read before drafting UX.", "# Objects\n"),
    }
    assert check(RULE, tmp_path, files) == []
    files.update({f"{NAMESPACE}/topic-{number:02}.md": _doc() for number in range(9)})
    found = _found(check(RULE, tmp_path / "capped", files))
    assert len(found) == 1 and "11 Markdown files" in found[0][2]


@pytest.mark.parametrize(
    ("evidence", "destination"),
    [
        ("", "reference/background"),
        ("system/domain/README.md", "reference/background"),
        ("steering/README.md", "reference/background"),
    ],
)
def test_legacy_namespace_glossary_names_canonical_path_without_moving(
    tmp_path: Path, evidence: str, destination: str
) -> None:
    path = "docs/packages/api/glossary.md"
    files = {".devkit/config.toml": _namespaces("api"), path: "# Legacy glossary\n"}
    if evidence:
        files[f"docs/packages/api/{evidence}"] = "project"
    found = check(RULE, tmp_path, files, targets=[path])
    assert len(found) == 1
    assert f"docs/packages/api/{destination}/glossary.md" in found[0].remediation
    assert not found[0].fixable
    assert (tmp_path / path).read_text() == files[path]


def _two_directories() -> dict[str, str]:
    files = {
        ".devkit/config.toml": _namespaces("api"),
        **_eleven(),
        **{f"{NAMESPACE}/topic-{number:02}.md": _doc() for number in range(11)},
        f"{NAMESPACE}/README.md": "# Steering\n",
        "docs/packages/other/reference/background/a.md": "# No frontmatter\n",
    }
    return files


def test_caps_and_targeting_apply_per_directory(tmp_path: Path) -> None:
    files = _two_directories()
    assert _found(check(RULE, tmp_path, files, targets=["docs/reference/background/topic-00.md"])) == [
        ("docs/reference/background/topic-10.md", 1, COUNT)
    ]
    assert _found(check(RULE, tmp_path, targets=[f"{NAMESPACE}/topic-00.md"])) == [
        (f"{NAMESPACE}/topic-10.md", 1, NAMESPACE_COUNT)
    ]
    assert _found(check(RULE, tmp_path)) == [
        ("docs/reference/background/topic-10.md", 1, COUNT),
        (f"{NAMESPACE}/topic-10.md", 1, NAMESPACE_COUNT),
    ]


def test_an_unregistered_namespace_directory_is_not_checked(tmp_path: Path) -> None:
    files = _two_directories()
    assert check(RULE, tmp_path, files, targets=["docs/packages/other/reference/background/a.md"]) == []
    unregistered = {k: v for k, v in files.items() if k != ".devkit/config.toml"}
    assert check(RULE, tmp_path / "none", unregistered, targets=[f"{NAMESPACE}/topic-00.md"]) == []


def test_mixed_package_checks_only_the_grouped_directory(tmp_path: Path) -> None:
    old = "docs/packages/api/steering/topic.md"
    current = f"{NAMESPACE}/topic.md"
    files = {".devkit/config.toml": _namespaces("api"), old: "bad", current: _doc(title=None)}
    [issue] = check(RULE, tmp_path, files)
    assert issue.file == current
    assert issue.message == "steering document has no title"
    assert not issue.fixable


def test_legacy_glossary_target_only_names_grouped_destination(tmp_path: Path) -> None:
    paths = ("docs/packages/api/steering/glossary.yaml", "docs/packages/api/reference/background/README.md")
    legacy = "docs/packages/api/glossary.md"
    files = {".devkit/config.toml": _namespaces("api"), legacy: _doc(), **dict.fromkeys(paths, "")}
    [issue] = check(RULE, tmp_path, files, targets=[legacy])
    assert issue.file == legacy
    assert f"{NAMESPACE}/glossary.md" in issue.remediation
    assert "steering/" not in issue.remediation
    assert not issue.fixable
