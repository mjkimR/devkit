"""The ``invalid`` list of the collected index (``SPEC-opt-in-contract-evidence`` AC-10)."""

from __future__ import annotations

import json

import pytest

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest, InvalidLink, MarkUse
from devkit_docs.features.evidence.services.index import build_index
from devkit_docs.features.evidence.services.sources import merge

INVALID = InvalidLink("t.py::a", "CAP-A-x#nope", "DOCS_RULE_UNRESOLVED", "no rule nope")


@pytest.mark.contract("CAP-DOCS-contract-evidence#invalid-arguments-in-the-index")
def test_the_index_writes_and_reads_its_invalid_list() -> None:
    index = build_index(
        1, [("t.py::a", [MarkUse("contract", ("CAP-A-x#first",))])], {"t.py::a": ("CAP-A-x#first",)}, [INVALID]
    )
    data = json.loads(json.dumps(index.to_dict()))
    assert data["version"] == 1
    assert data["invalid"] == [
        {"node": "t.py::a", "argument": "CAP-A-x#nope", "code": "DOCS_RULE_UNRESOLVED", "message": "no rule nope"}
    ]
    assert EvidenceIndex.from_dict(data) == index
    assert build_index(0, [], {}).to_dict()["invalid"] == []


def test_an_index_without_invalid_reads_as_an_empty_list() -> None:
    assert EvidenceIndex.from_dict({"version": 1, "collected": 0, "rules": {}}).invalid == ()


@pytest.mark.parametrize("invalid", [{}, [1], [{"node": "a", "argument": "b", "code": "C"}]])
def test_a_malformed_invalid_list_is_rejected(invalid: object) -> None:
    with pytest.raises(ValueError):
        EvidenceIndex.from_dict({"version": 1, "collected": 0, "rules": {}, "invalid": invalid})


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-validation")
def test_the_merged_index_lists_the_pytest_runs_invalid_links_then_each_sources() -> None:
    pytest_index = EvidenceIndex(1, {}, (INVALID,))
    source = {"CAP-A-x#first": [EvidenceTest("web/a.test.ts::a", True, None, False, source="web")]}
    dropped = InvalidLink("web/b.test.ts::b", "CAP-A-x", "CONTRACT_MARKER_INVALID", "not a rule ID", "web")
    assert merge(pytest_index, [(1, source, (dropped,))]).invalid == (INVALID, dropped)
