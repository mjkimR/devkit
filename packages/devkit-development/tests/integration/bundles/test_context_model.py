"""Each input row has its own obligation and reachable trace, including negative cases."""

import re
import tomllib
from collections import Counter
from pathlib import Path

import pytest

MODEL = (
    Path(__file__).resolve().parents[5]
    / "docs/direction/invariants/delivery/INV-development-context-verification/model"
)


def _keys(module: str, constructor: str) -> list[str]:
    return re.findall(rf'^    {constructor}\("(\w+)"', module, re.MULTILINE)


def _check_cases(table: str) -> set[str]:
    inputs = _keys((MODEL / "Cases.tla").read_text(), "Case")
    counts = Counter(_keys(table, "Ob"))
    assert len(inputs) == len(set(inputs))
    for case in sorted(set(inputs) | counts.keys()):
        assert case in inputs and counts[case] == 1, (
            f"Cases.tla / Expected.tla: {case} has {counts[case]} classifications. "
            "Compare its governing clause and any role exception."
        )
    return set(inputs)


@pytest.mark.contract("INV-development-context-verification#coverage-evidence")
def test_witness_per_case() -> None:
    cases = _check_cases((MODEL / "Expected.tla").read_text())
    runs = tomllib.loads((MODEL / "model.toml").read_text())["run"]
    witnesses = {r["config"]: r for r in runs if r["config"].startswith("Witness")}
    assert set(witnesses) == {f"Witness{k}.cfg" for k in cases}
    for key in cases:
        name = f"Witness{key}.cfg"
        run = witnesses[name]
        assert (run["module"], run["expect"], run["violates"]) == ("Routing", "invariant", "NoWitness")
        assert f'Suite = "{key}" Fault = "None"' in (MODEL / name).read_text()
    assert "Expected" not in (MODEL / "Delivery.tla").read_text().split("EXTENDS")[1].splitlines()[0]


@pytest.mark.contract("INV-development-context-verification#unique-classification")
@pytest.mark.parametrize("replacement", ["", '    Ob("Read", A, {}, {}),'])
def test_missing_or_conflicting_classification(replacement: str) -> None:
    table = (MODEL / "Expected.tla").read_text()
    row = next(line for line in table.splitlines() if 'Ob("Read"' in line)
    broken = table.replace(row, row + "\n" + replacement if replacement else "")
    with pytest.raises(AssertionError, match=r"Expected.tla: Read"):
        _check_cases(broken)
