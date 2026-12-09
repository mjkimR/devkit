"""The ``devkit.hygiene`` extension ``docs-remarks`` (``SPEC-volatile-remarks-store`` AC-11, AC-13). Fixture IDs
(CAP-X-alpha, CAP-X-none) are plain test data."""

from __future__ import annotations

import tomllib
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit.advisory import Level
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install

from devkit_docs.features.remarks.usecases.hygiene import remark_signals

CONTRACT = "CAP-DOCS-volatile-remarks"
HYGIENE_GROUP = "devkit.hygiene"
ENTRY = "devkit_docs.features.remarks.usecases.hygiene:remark_signals"
NAMESPACE_CONFIG = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'
PYPROJECT = Path(__file__).resolve().parents[4] / "pyproject.toml"

PKG = "20261201T000000Z-0000000b-pkg-drift"
CLEAN = "20261201T000000Z-0000000c-clean"
ZETA = "20261201T000000Z-0000000a-zeta-all"
PKG_PATH = f"docs/packages/pkg/remarks/alpha/{PKG}.md"
CLEAN_PATH = f"docs/remarks/alpha/{CLEAN}.md"
ZETA_PATH = f"docs/remarks/zeta/{ZETA}.md"
BROKEN_PATH = "docs/remarks/alpha/broken.md"


@pytest.fixture
def remarks(project: Path, remark: Callable[..., Path], digest: Callable[[str], str]) -> Path:
    """A global remark with four signals, a namespace remark with two, a remark without any and one invalid file."""
    (project / ".devkit/config.toml").write_text(NAMESPACE_CONFIG, encoding="utf-8")
    remark(ZETA_PATH, anchors=(("src/a.py", digest("old\n")),), renewals=3, body="See `CAP-X-none`.\n")
    remark(PKG_PATH, anchors=(("src/gone.py", digest("x")),), renewals=4)
    remark(CLEAN_PATH, anchors=(("src/a.py", digest("print('a')\n")),))
    return project


def _hygiene(project: Path, *strict: str) -> tuple[int, str]:
    result = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "hygiene", *strict, "-w", str(project)])
    return result.exit_code, result.stderr


@pytest.mark.contract(f"{CONTRACT}#remark-hygiene")
def test_one_notice_per_signal_of_every_remark_then_the_invalid_warnings(
    remarks: Path, remark: Callable[..., Path]
) -> None:
    remark(BROKEN_PATH, "x\n")
    found = remark_signals(remarks)
    assert found is not None
    signals = found[:-1]
    assert [(notice.code, notice.level) for notice in signals] == [("REMARK_SIGNAL", Level.NOTICE)] * 6
    assert [notice.message for notice in signals] == [
        f"{PKG}: drifted (anchor src/gone.py is missing)",
        f"{PKG}: promotion-candidate (renewed 4 times)",
        f"{ZETA}: drifted (anchor src/a.py changed)",
        f"{ZETA}: unresolved (CAP-X-none resolves to no document or rule)",
        f"{ZETA}: area-unknown (no indexed document carries the area zeta)",
        f"{ZETA}: promotion-candidate (renewed 3 times)",
    ]
    assert [list(notice.target_files) for notice in signals] == [[PKG_PATH]] * 2 + [[ZETA_PATH]] * 4
    assert f"docs remarks renew {PKG}`" in (signals[0].fix or "")
    assert signals[3].fix == f"Correct the ID in {ZETA_PATH}"
    assert signals[4].fix == f"Move {ZETA_PATH} into `docs/remarks/alpha/` of the area its targets now carry"
    assert all(notice.brief for notice in signals)
    invalid = found[-1]
    assert (invalid.code, invalid.level) == ("REMARK_INVALID", Level.WARNING)
    assert list(invalid.target_files) == [BROKEN_PATH]


@pytest.mark.contract(f"{CONTRACT}#remark-hygiene")
def test_none_without_any_remark_or_signal(
    project: Path, remark: Callable[..., Path], digest: Callable[[str], str]
) -> None:
    assert remark_signals(project) is None
    remark(CLEAN_PATH, anchors=(("src/a.py", digest("print('a')\n")),))
    assert remark_signals(project) is None


@pytest.mark.contract(f"{CONTRACT}#remark-hygiene")
def test_the_entry_point_is_declared() -> None:
    declared = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["entry-points"][HYGIENE_GROUP]
    assert declared["docs-remarks"] == ENTRY


@pytest.mark.contract(f"{CONTRACT}#remark-hygiene", f"{CONTRACT}#signals-never-block")
def test_the_hygiene_run_reports_them_without_blocking_or_changing_a_remark(
    remarks: Path,
    remark: Callable[..., Path],
    snapshot: Callable[[], dict[str, tuple[bytes, int]]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = install(monkeypatch, group=HYGIENE_GROUP, **{"docs-remarks": remark_signals})
    before = snapshot()
    for strict in ((), ("--strict",)):
        code, stderr = _hygiene(remarks, *strict)
        assert code == 0, stderr
        assert stderr.count("(REMARK_SIGNAL)") == 6
        assert stderr.count(f"(REMARK_SIGNAL) {ZETA}: ") == 4
        assert f"Correct the ID in {ZETA_PATH}" in stderr
        assert "REMARK_INVALID" not in stderr
    remark(BROKEN_PATH, "x\n")
    before[BROKEN_PATH] = snapshot()[BROKEN_PATH]
    code, stderr = _hygiene(remarks)
    assert code == 0, stderr
    assert stderr.count("(REMARK_INVALID)") == 1
    assert calls == ["docs-remarks"] * 3
    assert snapshot() == before
