"""The entry point rule reports missing installed files without repairing them."""

from pathlib import Path

from devkit_agt.features.rules import RuleContext, Severity, Snapshot, match_path
from devkit_agt.features.rules.services.testing import check, evaluate, load_rule, opened_files, write_files

from devkit_docs.features.documents.services.skeleton import seed_files

RULE = load_rule(__file__)
ROOT = "docs/README.md"
AREA = "docs/behavior/usecases/README.md"
DOC = "docs/behavior/usecases/orders/UC-create.md"
CONFIG = ".devkit/config.toml"
RECEIPT = ".devkit/installation.json"
FULL = '[presets]\ndocs = ["core", "docs-skeleton"]\n'


def test_core_only_warns_for_used_areas_even_in_fix_mode(tmp_path: Path) -> None:
    assert not check(RULE, tmp_path, {"docs/behavior/ux/README.md": "안내"})
    found = check(RULE, tmp_path, {DOC: "# Create"}, fix=True)
    assert {v.file for v in found} == {ROOT, AREA}
    for v in found:
        assert v.severity == Severity.WARNING and not v.fixable
        assert "uv run devkit docs skeleton --fix" in v.remediation
        assert not (tmp_path / v.file).exists()
    assert not check(RULE, tmp_path, {AREA: "주문", ROOT: "시작"})
    assert (tmp_path / AREA).read_text() == "주문"


def test_full_selection_uses_installed_inventory(tmp_path: Path) -> None:
    found = check(RULE, tmp_path, {CONFIG: FULL, ROOT: "시작"})
    assert {v.file for v in found} == set(seed_files()) - {ROOT}
    assert all("uv run devkit sync" in v.remediation for v in found)
    assert not any("steering/" in v.file for v in found)
    assert not (tmp_path / AREA).exists()


def test_inputs_and_exclusions(tmp_path: Path) -> None:
    write_files(tmp_path, {CONFIG: "", RECEIPT: "{}", ROOT: "start", DOC: "# Create", "src/main.py": ""})
    assert evaluate(RULE, tmp_path, targets=["src/main.py"]).skipped == [RULE.id]
    for target in (CONFIG, RECEIPT, DOC):
        assert [v.file for v in check(RULE, tmp_path, targets=[target])] == [AREA]
    for path in (AREA, DOC):
        assert not check(RULE, tmp_path, exclude=[path])
    with opened_files(tmp_path) as opened:
        check(RULE, tmp_path)
    inputs = getattr(RULE, "inputs", ())
    assert all(any(match_path(p, name) for p in inputs) for name in opened)


def test_staged_deletion_targets_only_the_deleted_entry(tmp_path: Path) -> None:
    write_files(tmp_path, {CONFIG: FULL, ROOT: "start"})
    snapshot = Snapshot(tmp_path, "staged", "tree", "base", (), (AREA,), ())
    assert [v.file for v in RULE.check(RuleContext(tmp_path, snapshot=snapshot))] == [AREA]
    assert not RULE.check(RuleContext(tmp_path, snapshot=snapshot, exclude=(AREA,)))


def test_symlinks_and_directories_do_not_trigger_restore(tmp_path: Path) -> None:
    write_files(tmp_path, {"other/config": FULL, "other/content.md": "example"})
    (tmp_path / CONFIG).parent.mkdir()
    (tmp_path / CONFIG).symlink_to(tmp_path / "other/config")
    (tmp_path / "docs").symlink_to(tmp_path / "other", target_is_directory=True)
    assert not check(RULE, tmp_path)
    (tmp_path / "docs").unlink()
    (tmp_path / CONFIG).unlink()
    (tmp_path / AREA).mkdir(parents=True)
    (tmp_path / ROOT).symlink_to(tmp_path / "absent")
    (tmp_path / "docs/system").symlink_to(tmp_path / "other", target_is_directory=True)
    found = check(RULE, tmp_path, {CONFIG: FULL})
    assert found and not any(v.file in {AREA, ROOT} or v.file.startswith("docs/system/") for v in found)
