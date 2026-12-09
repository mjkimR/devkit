"""The public area read: each signal's detail and fix, the ``every_root`` read and its ``REMARK_INVALID`` notices
(``SPEC-volatile-remarks-store`` AC-06)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.remarks.usecases.area import AreaRemarksUseCase

CONTRACT = "CAP-DOCS-volatile-remarks"
ZETA = "20261201T000000Z-0000000a-one"
PATH = f"docs/remarks/zeta/{ZETA}.md"


@pytest.mark.contract(f"{CONTRACT}#remark-signals", f"{CONTRACT}#authored-resolution")
def test_signal_details_and_fixes(project: Path, remark: Callable[..., Path], digest: Callable[[str], str]) -> None:
    remark(
        PATH,
        anchors=(("src/a.py", digest("old\n")), ("src/gone.py", digest("x"))),
        renewals=3,
        body="See `CAP-X-none`.\n",
    )
    remark("docs/remarks/zeta/broken.md", "x\n")
    report = AreaRemarksUseCase().execute(DocumentIndex.load(project), "Zeta", every_root=True)
    [view] = report.remarks
    signals = {signal.name: signal for signal in view.signals}
    assert list(signals) == ["drifted", "unresolved", "area-unknown", "promotion-candidate"]
    assert signals["drifted"].detail == "anchor src/a.py changed; anchor src/gone.py is missing"
    assert f"docs remarks renew {ZETA}`; edit or delete {PATH}" in signals["drifted"].fix
    assert signals["unresolved"].detail == "CAP-X-none resolves to no document or rule"
    assert signals["unresolved"].fix == f"Correct the ID in {PATH}"
    assert signals["area-unknown"].detail == "no indexed document carries the area zeta"
    assert signals["area-unknown"].fix == f"Move {PATH} into `docs/remarks/alpha/` of the area its targets now carry"
    assert signals["promotion-candidate"].detail == "renewed 3 times"
    assert [notice.code for notice in report.notices] == ["REMARK_INVALID"]
    assert "docs/remarks/zeta/broken.md" in report.notices[0].message
    assert AreaRemarksUseCase().execute(DocumentIndex.load(project), "alpha", every_root=True).remarks == []
