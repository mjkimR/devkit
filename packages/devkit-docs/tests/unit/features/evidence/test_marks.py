"""Contract mark forms, the counting rule and the index records (``SPEC-contract-test-marker`` AC-03 and AC-08)."""

from __future__ import annotations

import pytest

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest, MarkUse
from devkit_docs.features.evidence.services.index import build_index
from devkit_docs.features.evidence.services.marks import counting, rule_arguments


def test_rule_ids_pass_the_form_check() -> None:
    rules, problems = rule_arguments(MarkUse("contract", ("CAP-A-x#first", "CAP-A-x#Bad")))
    assert rules == ("CAP-A-x#first", "CAP-A-x#Bad")  # slug validity is the index's call
    assert problems == ()


@pytest.mark.parametrize(
    ("mark", "argument"),
    [
        (MarkUse("contract"), "-"),
        (MarkUse("contract", ("CAP-A-x",)), "CAP-A-x"),
        (MarkUse("contract", (3,)), "3"),
        (MarkUse("contract", ("ADR-a#first",)), "ADR-a#first"),
        (MarkUse("contract", (), {"rule": "CAP-A-x#first"}), "rule='CAP-A-x#first'"),
    ],
)
def test_malformed_parts_are_contract_marker_invalid(mark: MarkUse, argument: str) -> None:
    rules, problems = rule_arguments(mark)
    assert rules == ()
    assert [(problem.argument, problem.error.code) for problem in problems] == [(argument, "CONTRACT_MARKER_INVALID")]


@pytest.mark.parametrize(
    ("marks", "expected"),
    [
        ((), (True, None, False)),
        ((MarkUse("skip"),), (False, "skip", False)),
        ((MarkUse("skip", ("why",)),), (False, "skip", False)),
        ((MarkUse("xfail"),), (False, "xfail", False)),
        ((MarkUse("xfail", (), {"reason": "r", "strict": True}),), (False, "xfail", False)),
        ((MarkUse("xfail", (True,)),), (True, None, True)),
        ((MarkUse("xfail", (), {"condition": False}),), (True, None, True)),
        ((MarkUse("skipif", (True,)),), (True, None, True)),
        ((MarkUse("skipif", ("sys.platform == 'x'",)),), (True, None, True)),
        ((MarkUse("skipif", (False,)), MarkUse("skip")), (False, "skip", True)),
        ((MarkUse("xfail"), MarkUse("skip")), (False, "skip", False)),
        ((MarkUse("parametrize", ("a", [1])),), (True, None, False)),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#counted-tests")
def test_counting_follows_the_mark_form(marks: tuple[MarkUse, ...], expected: tuple[bool, str | None, bool]) -> None:
    assert counting(marks) == expected


@pytest.mark.contract("CAP-DOCS-contract-evidence#collected-index")
def test_build_index_lists_tests_under_each_canonical_rule() -> None:
    tests = [("t.py::a", [MarkUse("contract")]), ("t.py::b", [MarkUse("xfail")]), ("t.py::c", [])]
    rules = {"t.py::a": ("CAP-A-x#first", "CAP-A-x#second"), "t.py::b": ("CAP-A-x#first",)}
    index = build_index(7, tests, rules)
    assert index.collected == 7
    assert index.tests("CAP-A-x#first") == (
        EvidenceTest("t.py::a", True, None, False),
        EvidenceTest("t.py::b", False, "xfail", False),
    )
    assert index.tests("CAP-A-x#second") == (EvidenceTest("t.py::a", True, None, False),)
    assert index.tests("CAP-B-y#only") == ()


def test_the_index_round_trips_through_json_values() -> None:
    index = EvidenceIndex(2, {"CAP-A-x#first": (EvidenceTest("t.py::a", False, "skip", True),)})
    assert EvidenceIndex.from_dict(index.to_dict()) == index


@pytest.mark.parametrize(
    "data",
    [
        [],
        {"version": 2, "collected": 0, "rules": {}},
        {"version": 1, "collected": -1, "rules": {}},
        {"version": 1, "collected": True, "rules": {}},
        {"version": 1, "collected": 0, "rules": []},
        {"version": 1, "collected": 0, "rules": {"CAP-A-x#first": {}}},
        {"version": 1, "collected": 0, "rules": {"CAP-A-x#first": [{"node": "n", "counted": 1, "conditional": False}]}},
        {
            "version": 1,
            "collected": 0,
            "rules": {"R": [{"node": "n", "counted": True, "reason": "x", "conditional": False}]},
        },
    ],
)
def test_a_malformed_index_is_refused(data: object) -> None:
    with pytest.raises(ValueError):
        EvidenceIndex.from_dict(data)
