"""``devkit docs remarks list``: ordering, filters, selection, JSON, every signal, and invalid files skipped with a
warning (``SPEC-volatile-remarks-store`` AC-05, AC-06, AC-09, AC-11)."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import Result
from docs_support.types import Write

CONTRACT = "CAP-DOCS-volatile-remarks"
NAMESPACE_CONFIG = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'
A1 = "20261201T000000Z-0000000a-one"
A2 = "20261202T000000Z-0000000b-two"
G1 = "20261201T000000Z-0000000c-ghost"


def _remark_lines(result: Result) -> list[str]:
    return [line for line in result.stdout.splitlines() if line.startswith("[REMARK:")]


@pytest.fixture
def listed(project: Path, remark: Callable[..., Path], digest: Callable[[str], str]) -> Path:
    remark(f"docs/remarks/alpha/{A2}.md", kind="boundary", targets=("CAP-X-alpha", "CAP-X-alpha#first"))
    remark(f"docs/remarks/alpha/{A1}.md", anchors=(("src/a.py", digest("print('a')\n")),))
    remark(f"docs/remarks/gamma/{G1}.md", kind="diagnostic")
    return project


@pytest.mark.contract(f"{CONTRACT}#list", f"{CONTRACT}#remark-reads")
def test_list_orders_by_area_then_id(listed: Path, docs: Callable[..., Result]) -> None:
    result = docs("list")
    assert result.exit_code == 0, result.output
    assert _remark_lines(result) == [
        f"[REMARK: {A1} area=alpha kind=caveat targets=CAP-X-alpha signals=- renewals=0 "
        f"path=docs/remarks/alpha/{A1}.md]",
        f"[REMARK: {A2} area=alpha kind=boundary targets=CAP-X-alpha,CAP-X-alpha#first signals=- renewals=0 "
        f"path=docs/remarks/alpha/{A2}.md]",
        f"[REMARK: {G1} area=gamma kind=diagnostic targets=CAP-X-alpha signals=area-unknown renewals=0 "
        f"path=docs/remarks/gamma/{G1}.md]",
    ]
    assert result.stderr == ""


@pytest.mark.contract(f"{CONTRACT}#list")
def test_list_filters_and_reports_no_match(listed: Path, docs: Callable[..., Result]) -> None:
    gamma = docs("list", "GAMMA")
    assert gamma.exit_code == 0 and [line.split()[1] for line in _remark_lines(gamma)] == [G1]
    assert "signals=area-unknown" in gamma.stdout
    assert [line.split()[1] for line in _remark_lines(docs("list", "--kind", "boundary"))] == [A2]
    assert [line.split()[1] for line in _remark_lines(docs("list", "--signal", "area-unknown"))] == [G1]
    for args in (("list", "--kind", "unverified"), ("list", "delta"), ("list", "alpha", "--signal", "drifted")):
        result = docs(*args)
        assert result.exit_code == 0 and result.stdout.strip() == "[OK: remarks=0]", args
    assert docs("list", "--kind", "nope").exit_code == 2
    assert docs("list", "--signal", "nope").exit_code == 2


@pytest.mark.contract(f"{CONTRACT}#list")
def test_list_json(listed: Path, docs: Callable[..., Result], digest: Callable[[str], str]) -> None:
    result = docs("list", "alpha", "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert list(data) == ["remarks", "notices"] and data["notices"] == []
    first = data["remarks"][0]
    assert list(first) == [
        "id",
        "area",
        "kind",
        "targets",
        "anchors",
        "signals",
        "renewals",
        "valid_while",
        "tracked_by",
        "path",
    ]
    assert first["anchors"] == [{"path": "src/a.py", "digest": digest("print('a')\n")}]
    assert first["signals"] == [] and first["valid_while"] is None and first["tracked_by"] is None


@pytest.mark.contract(f"{CONTRACT}#remark-selection", f"{CONTRACT}#list")
def test_list_selects_namespaces_as_area_does(
    project: Path, docs: Callable[..., Result], remark: Callable[..., Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    (project / ".devkit/config.toml").write_text(
        NAMESPACE_CONFIG + '[[tool.docs.namespaces]]\nname = "other"\npath = "packages/other"\n', encoding="utf-8"
    )
    remark(f"docs/remarks/alpha/{A1}.md")
    remark(f"docs/packages/pkg/remarks/alpha/{A2}.md")
    remark(f"docs/packages/other/remarks/alpha/{G1}.md")

    def ids(*args: str) -> list[str]:
        result = docs("list", *args)
        assert result.exit_code == 0, result.output
        return [line.split()[1] for line in _remark_lines(result)]

    monkeypatch.chdir(project)
    assert ids() == [A1, G1, A2]
    assert ids("--all-namespaces") == [A1, G1, A2]
    assert ids("--namespace", "pkg") == [A1, A2]
    assert ids("--namespace", "global") == [A1]
    (project / "packages/pkg").mkdir(parents=True)
    monkeypatch.chdir(project / "packages/pkg")
    assert ids() == [A1, A2]
    assert docs("list", "--namespace", "pkg", "--all-namespaces").exit_code == 2


@pytest.mark.contract(f"{CONTRACT}#remark-signals", f"{CONTRACT}#handed-off-proposal-ids")
def test_each_signal_in_order(
    project: Path,
    docs: Callable[..., Result],
    remark: Callable[..., Path],
    doc: Callable[..., str],
    digest: Callable[[str], str],
    write: Write,
) -> None:
    write("docs/behavior/capabilities/x/CAP-X-gone.md", doc("CAP-X-gone", area="alpha", status="retired"))
    write("docs/direction/decisions/ADR-old.md", doc("ADR-old", status="superseded"))
    write("specs/2026-12/20261201-new/spec.md", doc("SPEC-new", status="in-progress"))
    write("src/crlf.py", "a\nb\n")
    write("src/gone.py", "x\n")
    write("src/b.py", "changed\n")
    remarks = {
        "drifted": ("20261201T000000Z-00000001-drift", {"anchors": (("src/b.py", digest("old\n")),)}),
        "missing": ("20261201T000000Z-00000002-missing", {"anchors": (("src/gone.py", digest("x\n")),)}),
        "settled": ("20261201T000000Z-00000003-settled", {"targets": ("CAP-X-gone",)}),
        "closed": ("20261201T000000Z-00000004-closed", {"extra": "tracked_by: ADR-old\n"}),
        "unresolved": (
            "20261201T000000Z-00000005-unresolved",
            {"body": "See `CAP-X-nowhere` and `CAP-X-alpha#nope`.\n"},
        ),
        "promotion": ("20261201T000000Z-00000006-promotion", {"renewals": 3}),
        "handed": (
            "20261201T000000Z-00000007-handed",
            {"targets": ("PROP-new",), "anchors": (("src/crlf.py", digest("a\nb\n")),)},
        ),
        "all": (
            "20261201T000000Z-00000008-all",
            {
                "targets": ("CAP-X-gone", "CAP-X-missing"),
                "anchors": (("src/b.py", digest("old\n")),),
                "extra": "tracked_by: ADR-old\n",
                "renewals": 4,
            },
        ),
    }
    for name, (remark_id, fields) in remarks.items():
        area = "zeta" if name == "all" else "alpha"
        remark(f"docs/remarks/{area}/{remark_id}.md", **fields)
    (project / "src/gone.py").unlink()
    (project / "src/crlf.py").write_bytes(b"a\r\nb\r\n")
    result = docs("list", "--format", "json")
    assert result.exit_code == 0, result.output
    signals = {item["id"]: item["signals"] for item in json.loads(result.stdout)["remarks"]}
    expected = {
        "drifted": ["drifted"],
        "missing": ["drifted"],
        "settled": ["target-settled"],
        "closed": ["issue-closed"],
        "unresolved": ["unresolved"],
        "promotion": ["promotion-candidate"],
        "handed": [],
        "all": ["drifted", "target-settled", "issue-closed", "unresolved", "area-unknown", "promotion-candidate"],
    }
    assert signals == {remarks[name][0]: value for name, value in expected.items()}
    assert docs("list", "--signal", "drifted", "--strict").exit_code == 0


@pytest.mark.contract(f"{CONTRACT}#remark-reads")
def test_invalid_files_are_skipped_with_a_warning(
    project: Path, docs: Callable[..., Result], remark: Callable[..., Path]
) -> None:
    remark(f"docs/remarks/alpha/{A1}.md")
    remark("docs/remarks/alpha/README.md", "# Remarks\n")
    remark("docs/remarks/alpha/notes.txt", "not markdown\n")
    invalid = {
        "docs/remarks/alpha/20261201T000000Z-00000001-noparse.md": "---\nkind: [\n---\nB.\n",
        "docs/remarks/alpha/20261201T000000Z-00000002-nofield.md": "---\nkind: caveat\n---\nB.\n",
        "docs/remarks/alpha/20261201T000000Z-00000003-withid.md": None,
        "docs/remarks/alpha/20261201T000000Z-00000004-conflict.md": None,
        "docs/remarks/alpha/badname.md": None,
        "docs/remarks/stray.md": None,
        "docs/remarks/alpha/deep/20261201T000000Z-00000005-deep.md": None,
        "docs/remarks/alpha/20261201T000000Z-00000006-bool.md": None,
    }
    for path, text in invalid.items():
        remark(path, text)
    remark("docs/remarks/alpha/20261201T000000Z-00000003-withid.md", extra="id: CAP-X-ghost\n")
    remark(
        "docs/remarks/alpha/20261201T000000Z-00000004-conflict.md",
        body="<<<<<<< HEAD\nA.\n=======\nB.\n>>>>>>> branch\n",
    )
    remark("docs/remarks/alpha/20261201T000000Z-00000006-bool.md", renewals=True)  # type: ignore[arg-type]
    result = docs("list")
    assert result.exit_code == 0, result.output
    assert [line.split()[1] for line in _remark_lines(result)] == [A1]
    warnings = [line for line in result.stderr.splitlines() if "REMARK_INVALID" in line]
    assert len(warnings) == len(invalid)
    for path in invalid:
        assert path in result.stderr
    assert "README.md" not in result.stderr and "notes.txt" not in result.stderr
    assert docs("list", strict=True).exit_code == 1
    assert len(json.loads(docs("list", "alpha", "--format", "json").stdout)["notices"]) == len(invalid) - 2


@pytest.mark.contract(f"{CONTRACT}#signals-never-block")
def test_list_never_changes_a_remark(
    project: Path,
    docs: Callable[..., Result],
    remark: Callable[..., Path],
    digest: Callable[[str], str],
    snapshot: Callable[[], dict[str, tuple[bytes, int]]],
) -> None:
    remark(f"docs/remarks/gamma/{G1}.md", targets=("CAP-X-missing",), renewals=5, anchors=(("src/a.py", digest("x")),))
    os.utime(project / f"docs/remarks/gamma/{G1}.md", ns=(1_000_000_000, 1_000_000_000))
    before = snapshot()
    for strict in (False, True):
        result = docs("list", strict=strict)
        assert result.exit_code == 0, result.output
        assert "drifted,unresolved,area-unknown,promotion-candidate" in result.stdout
    assert snapshot() == before


@pytest.mark.contract(f"{CONTRACT}#remark-reads")
def test_unsafe_area_directories_and_control_character_anchors_are_invalid(
    project: Path, docs: Callable[..., Result], remark: Callable[..., Path]
) -> None:
    invalid = [
        "docs/remarks/Gamma/20261201T000000Z-00000001-upper.md",
        "docs/remarks/my area/20261201T000000Z-00000002-space.md",
        "docs/remarks/alpha/20261201T000000Z-00000003-nul.md",
    ]
    remark(invalid[0])
    remark(invalid[1])
    remark(invalid[2], anchors=(('"src/a\\0.py"', "sha256:" + "0" * 64),))
    result = docs("list")
    assert result.exit_code == 0, result.output
    assert result.stdout.strip() == "[OK: remarks=0]"
    warnings = [line for line in result.stderr.splitlines() if "REMARK_INVALID" in line]
    assert len(warnings) == len(invalid)
    for path in invalid:
        assert path in result.stderr
    assert "lower-cased safe area directory" in result.stderr and "control characters" in result.stderr
