"""The merge of evidence source indexes (``CAP-DOCS-contract-evidence`` section 3.7)."""

from __future__ import annotations

import pytest

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.services.sources import merge, source_tests


def _test(node: str, counted: bool = True) -> EvidenceTest:
    return EvidenceTest(node, counted, None if counted else "skip", False)


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-in-the-report")
def test_pytest_tests_come_first_then_each_source_sorted_by_node() -> None:
    pytest_index = EvidenceIndex(2, {"CAP-A-x#first": (_test("t.py::z"), _test("t.py::a"))})
    web = source_tests(
        "web",
        EvidenceIndex(4, {"CAP-A-old#first": (_test("w::b"), _test("w::a")), "CAP-A-x#first": (_test("w::b"),)}),
        {"CAP-A-old#first": "CAP-A-x#first", "CAP-A-x#first": "CAP-A-x#first"},
    )
    cli = source_tests(
        "cli", EvidenceIndex(1, {"CAP-B-y#only": (_test("c::a", False),)}), {"CAP-B-y#only": "CAP-B-y#only"}
    )
    merged = merge(pytest_index, [(4, web, ()), (1, cli, ())])
    assert merged.collected == 7
    assert [(test.node, test.source) for test in merged.tests("CAP-A-x#first")] == [
        ("t.py::z", "pytest"),
        ("t.py::a", "pytest"),
        ("w::a", "web"),
        ("w::b", "web"),
    ]
    assert [(test.node, test.source, test.counted) for test in merged.tests("CAP-B-y#only")] == [("c::a", "cli", False)]
