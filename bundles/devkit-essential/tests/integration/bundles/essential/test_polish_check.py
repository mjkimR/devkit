"""Exercise the shipped inspection helper outside a project."""

import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[4] / "src/devkit_essential/bundles/essential/bundle/skills/kit-polish-skill"
SCRIPT = SKILL / "scripts/inspect_skill.py"
pytestmark = pytest.mark.contract("CAP-DIST-essential-bundle#skill-inspection")


def _run(root: Path, status: int) -> str:
    result = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(root)],
        cwd=root.parent,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == status, (result.stdout, result.stderr)
    assert not result.stderr
    return result.stdout


@pytest.fixture
def target(tmp_path: Path) -> Path:
    root = tmp_path / "demo"
    (root / "references").mkdir(parents=True)
    (root / "SKILL.md").write_text(
        "---\nname: demo\ndescription: >-\n  Inspect\n  files\n---\n[go](references/a.md#part)\n", encoding="utf-8"
    )
    (root / "references/a.md").write_text(
        "# Part\n[back](../SKILL.md)\n`[sample](skip.md)`\n~~~md\n[example](skip.md)\n~~~\n",
        encoding="utf-8",
    )
    return root


def test_standalone_read_only_and_stable(target: Path) -> None:
    before = {p: p.read_bytes() for p in target.rglob("*") if p.is_file()}
    output = _run(target, 0)
    assert output == _run(target, 0)
    assert "FIELD description length=13" in output
    assert "SIZE references/a.md" in output
    assert before == {p: p.read_bytes() for p in target.rglob("*") if p.is_file()}


@pytest.mark.parametrize(
    ("change", "expected", "status"),
    [
        ("[angle](<references/a.md>)", "SIZE SKILL.md", 0),
        ("[external](<https://example.org/>)", "SIZE SKILL.md", 0),
        ("[lost](gone.md)", "missing link gone.md", 1),
        ("[complex](a(b).md)", "complex link", 2),
        ("[outside](../note.md)", "outside target", 2),
        ("[ref]: other.md", "reference definition", 2),
        ("[remote](https://example.org/x)", "SIZE SKILL.md", 0),
    ],
)
def test_local_links(target: Path, change: str, expected: str, status: int) -> None:
    with (target / "SKILL.md").open("a", encoding="utf-8") as file:
        file.write(change + "\n")
    assert expected in _run(target, status)


@pytest.mark.parametrize(
    ("header", "status"),
    [
        ("name:demo\ndescription: test", 2),
        ("name: demo\ndescription:test", 2),
        ("name: other\ndescription: test", 1),
        ("name: demo\ndescription: ''", 1),
        ("name: demo\ndescription: " + "a" * 1024, 0),
        ("name: demo\ndescription: " + "a" * 1025, 1),
        ("name: demo\ndescription: |+\n  Multi", 2),
    ],
)
def test_frontmatter(target: Path, header: str, status: int) -> None:
    (target / "SKILL.md").write_text(f"---\n{header}\n---\n", encoding="utf-8")
    _run(target, status)


def test_skill_uses_its_own_helper() -> None:
    assert "scripts/inspect_skill.py" in (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert f"FIELD name length={len(SKILL.name)}" in _run(SKILL, 0)
