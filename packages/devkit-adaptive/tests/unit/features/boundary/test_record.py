"""Boundary record schema 1 parsing."""

import pytest
from devkit_adaptive.features.boundary.models.record import BoundaryRecord

HEAD = "1" * 40
DIGEST = "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"


def data(**changes):
    value = {
        "schema": 1,
        "task": "engine",
        "worktree": "/work/wt",
        "head": HEAD,
        "scope": ["src/engine"],
        "commit": True,
        "dirty_at_assign": {"notes.txt": DIGEST, "gone.txt": None},
        "recorded_at": "2026-12-10T09:00:00Z",
    }
    value.update(changes)
    return value


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-snapshot")
def test_round_trip():
    record = BoundaryRecord.from_dict(data(), "engine")
    assert record.to_dict() == data()


@pytest.mark.contract("CAP-DLV-adaptive-kernel#corrupt-record")
@pytest.mark.parametrize(
    "value",
    [
        [],
        data(schema=2),
        data(task="other"),
        data(head="HEAD"),
        data(scope=[]),
        data(scope=[""]),
        data(scope="src"),
        data(commit="yes"),
        data(dirty_at_assign={"a": "not-a-digest"}),
        data(dirty_at_assign=["a"]),
        data(worktree=""),
        data(recorded_at=None),
        data(extra=1),
        {key: value for key, value in data().items() if key != "scope"},
    ],
)
def test_invalid_records_are_refused(value):
    with pytest.raises(ValueError):
        BoundaryRecord.from_dict(value, "engine")
