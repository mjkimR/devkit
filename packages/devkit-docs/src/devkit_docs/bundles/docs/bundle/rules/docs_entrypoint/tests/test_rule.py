"""Shared area guides match installed bytes in the selected workspace or snapshot."""

from pathlib import Path

from devkit_agt.features.rules import RuleContext, Severity, Snapshot, match_path
from devkit_agt.features.rules.services.testing import check, evaluate, load_rule, opened_files, write_files
from devkit_dist.base.docs_layout import GUIDE_PATHS, render_guide

RULE = load_rule(__file__)
AREA = "docs/behavior/usecases/README.md"
LOCAL = "docs/behavior/usecases/LOCAL.md"
CONFIG = ".devkit/config.toml"
RECEIPT = ".devkit/installation.json"


def _installed() -> dict[str, str]:
    guides = Path(__file__).resolve().parents[3] / "guides"
    return {
        name: render_guide(name, (guides / name.removeprefix("docs/")).read_bytes()).decode() for name in GUIDE_PATHS
    }


def test_all_guides_required_even_in_fix_mode(tmp_path: Path) -> None:
    found = check(RULE, tmp_path, {"docs/README.md": "시작", LOCAL: "주문"}, fix=True)
    assert {v.file for v in found} == set(GUIDE_PATHS)
    for v in found:
        assert v.severity == Severity.ERROR and not v.fixable
        assert "uv run devkit sync" in v.remediation and "LOCAL.md" in v.remediation
        assert not (tmp_path / v.file).exists()
    assert not check(RULE, tmp_path, _installed())
    assert (tmp_path / LOCAL).read_text() == "주문"


def test_edits_preserved_and_reported_byte_for_byte(tmp_path: Path) -> None:
    files = _installed()
    files[AREA] += "주문"
    found = check(RULE, tmp_path, files, fix=True)
    assert [v.file for v in found] == [AREA]
    assert "Modified" in found[0].message
    assert (tmp_path / AREA).read_text() == files[AREA]


def test_inputs_and_exclusions(tmp_path: Path) -> None:
    write_files(tmp_path, {CONFIG: "", RECEIPT: "{}", LOCAL: "local", AREA: "edited"})
    assert evaluate(RULE, tmp_path, targets=[LOCAL]).skipped == [RULE.id]
    for target in (CONFIG, RECEIPT):
        assert {v.file for v in check(RULE, tmp_path, targets=[target])} == set(GUIDE_PATHS)
    assert [v.file for v in check(RULE, tmp_path, targets=[AREA])] == [AREA]
    assert not check(RULE, tmp_path, targets=[AREA], exclude=[AREA])
    write_files(tmp_path, _installed())
    with opened_files(tmp_path) as opened:
        check(RULE, tmp_path)
    inputs = getattr(RULE, "inputs", ())
    assert all(any(match_path(p, name) for p in inputs) for name in opened)


def test_staged_deletion_targets_only_the_deleted_entry(tmp_path: Path) -> None:
    snapshot = Snapshot(tmp_path, "staged", "tree", "base", (), (AREA,), ())
    assert [v.file for v in RULE.check(RuleContext(tmp_path, snapshot=snapshot))] == [AREA]
    assert not RULE.check(RuleContext(tmp_path, snapshot=snapshot, exclude=(AREA,)))


def test_unsafe_paths_rejected_even_if_target_has_expected_bytes(tmp_path: Path) -> None:
    write_files(tmp_path, _installed())
    guide = tmp_path / AREA
    other = tmp_path / "other"
    guide.rename(other)
    guide.symlink_to(other)
    assert [v.file for v in check(RULE, tmp_path)] == [AREA]
    guide.unlink()
    guide.mkdir()
    assert [v.file for v in check(RULE, tmp_path)] == [AREA]
    guide.rmdir()
    other.rename(guide)
    guide.parent.rename(other)
    guide.parent.symlink_to(other, target_is_directory=True)
    assert [v.file for v in check(RULE, tmp_path)] == [AREA]
