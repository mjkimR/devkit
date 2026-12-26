"""The run record, the checker pin and the reading of TLC's output."""

from __future__ import annotations

import json

import pytest

from devkit_docs.features.invariant_models.models.errors import ModelCheckerUndeclaredError
from devkit_docs.features.invariant_models.models.outcome import OutputScan, read_outcome
from devkit_docs.features.invariant_models.models.pin import CheckerPin, checker_pin
from devkit_docs.features.invariant_models.models.record import (
    RecordFormatError,
    RunRecord,
    parse_record,
    render_record,
)

CAP = "CAP-DOCS-invariant-models"
RECORD = RunRecord("INV-x", "a" * 64, {"subject": "b" * 64})
PIN: dict[str, object] = {"path": "~/.cache/a.jar", "version": "1.7.4", "sha256": "0" * 64}


@pytest.mark.contract(f"{CAP}#run-record")
def test_a_record_reads_back() -> None:
    text = render_record(RECORD)
    assert text.startswith('{\n  "digest": "') and text.endswith("}\n")
    assert parse_record(text.encode()) == RECORD


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"version": 2}, "version 2"),
        ({"version": True}, "version True"),
        ({"digest": "A" * 64}, "malformed"),
        ({"inputs": {"subject": "x"}}, "malformed"),
        ({"inputs": []}, "malformed"),
        ({"extra": 1}, "malformed"),
    ],
)
def test_another_shape_or_version_is_no_record(change: dict[str, object], reason: str) -> None:
    value = json.loads(render_record(RECORD)) | change
    with pytest.raises(RecordFormatError, match=reason):
        parse_record(json.dumps(value).encode())


@pytest.mark.parametrize("data", [b"", b"[]", b"\xff", b"<<<<<<< a\n{}\n"])
def test_unreadable_bytes_are_no_record(data: bytes) -> None:
    with pytest.raises(RecordFormatError):
        parse_record(data)


@pytest.mark.contract(f"{CAP}#project-checker")
@pytest.mark.parametrize("path", ["~/.cache/a.jar", "tools/a.jar"])
def test_a_pin_names_one_file(path: str) -> None:
    assert checker_pin(PIN | {"path": path}) == CheckerPin(path, "1.7.4", "0" * 64)


@pytest.mark.contract(f"{CAP}#invalid-pin")
@pytest.mark.parametrize(
    "raw",
    [
        None,
        {},
        {key: value for key, value in PIN.items() if key != "version"},
        PIN | {"url": "x"},
        PIN | {"version": 1.7},
        PIN | {"version": " "},
        PIN | {"sha256": "A" * 64},
        PIN | {"sha256": "0" * 63},
        PIN | {"path": "/opt/a.jar"},
        PIN | {"path": "../a.jar"},
        PIN | {"path": "~/../a.jar"},
        PIN | {"path": "~/"},
    ],
)
def test_a_missing_or_malformed_pin_is_undeclared(raw: dict[str, object] | None) -> None:
    with pytest.raises(ModelCheckerUndeclaredError):
        checker_pin(raw)


# The lines TLC v1.7.4 writes, taken from real runs.
@pytest.mark.contract(f"{CAP}#expected-result")
@pytest.mark.parametrize(
    ("code", "output", "actual"),
    [
        (0, "Model checking completed. No error has been found.\n  Estimates of the probability", "holds"),
        (
            12,
            "Error: Invariant NoReopening is violated.\nError: The behavior up to this point is:",
            "invariant:NoReopening",
        ),
        (12, "Error: Invariant InitBad is violated by the initial state:\nx = 0", "invariant:InitBad"),
        (13, "Error: Temporal properties were violated.\n\nError: The following behavior", "temporal"),
        (
            13,
            "Error: Property line 9, col 10 to line 9, col 14 of module M is violated by the initial state:",
            "temporal",
        ),
        (13, "Error: Action property NoReopening is violated.\nError: The behavior up to this point is:", "temporal"),
        (75, "Error: The second argument of < should be an integer, but instead it is:", "error"),
        (150, "Error: Parsing or semantic analysis failed.", "error"),
        (255, "Error: TLC threw an unexpected exception.", "error"),
        (-9, "", "error"),
        (13, "Error: Invariant A is violated.", "error"),
        (12, "Error: Temporal properties were violated.", "error"),
        (12, "Error: Invariant A is violated.\nError: Invariant B is violated.", "error"),
        (0, "Error: Invariant A is violated.\nModel checking completed. No error has been found.", "error"),
    ],
)
def test_exit_code_and_message_must_agree(code: int, output: str, actual: str) -> None:
    outcome = read_outcome(code, OutputScan(output.split("\n")))
    assert outcome.actual == actual
    assert bool(outcome.detail) == (actual == "error")


def test_the_tail_keeps_the_first_error() -> None:
    lines = ["Error: The first cause", *(f"line {number}" for number in range(500)), "", "x" * 5000]
    tail = OutputScan(lines).tail
    assert (tail[0], tail[-2]) == ("Error: The first cause", "line 499")
    assert len(tail) <= 13 and max(map(len, tail)) <= 300
