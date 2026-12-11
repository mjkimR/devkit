"""Lock-free global reads repeat under the shared lock when a first writer appears meanwhile (CAP-DIST-global-scope)."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.errors import PendingTransactionError
from devkit_dist.features.distribution.models.layout import GLOBAL_LAYOUT
from devkit_dist.features.distribution.usecases.global_sync import _read_consistently


def writer_appears(home: Path) -> None:
    (home / GLOBAL_LAYOUT.lock).parent.mkdir(parents=True, exist_ok=True)
    (home / GLOBAL_LAYOUT.lock).touch()


def test_a_read_without_a_writer_takes_no_lock(tmp_path: Path) -> None:
    assert _read_consistently(tmp_path, lambda: "read") == "read"
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("raises", [False, True])
def test_a_writer_appearing_during_the_read_repeats_it(tmp_path: Path, raises: bool) -> None:
    calls: list[int] = []

    def read() -> int:
        calls.append(len(calls))
        if len(calls) == 1:
            writer_appears(tmp_path)
            if raises:
                raise PendingTransactionError("an interrupted synchronization left its journal")
        return len(calls)

    assert _read_consistently(tmp_path, read) == 2


def test_a_failure_without_a_writer_is_raised(tmp_path: Path) -> None:
    def read() -> None:
        raise PendingTransactionError("an interrupted synchronization left its journal")

    with pytest.raises(PendingTransactionError):
        _read_consistently(tmp_path, read)
