"""Choice declarations are independent of citations, examples and the heading's filename."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents.models.choices import Reason, Source
from devkit_docs.features.documents.models.rules import rules_with_markers


def _source(text: str) -> Source:
    rules, _ = rules_with_markers(text)
    item = Source("CAP-D-test", "global", "docs/test.md", "delivery", True, "active", text.splitlines(), rules)
    item.scan(text)
    return item


def test_only_visible_scoped_adoptions() -> None:
    item = _source(
        "---\nApplies: global/ignored\n---\n## Explicit orchestration\n"
        "Applies: global/delegation\nApplies: global/intent/delegation#coordinator\n\n"
        "Example: `CAP-D-example`.\n<!--\nApplies: global/ignored\n-->\n"
        "~~~text\nApplies: global/ignored\n~~~\n\n    Applies: global/ignored\n"
    )
    (block,) = item.declarations
    assert block.scope == "explicit-orchestration"
    assert block.fields == {"Applies": ["global/delegation", "global/intent/delegation#coordinator"]}
    assert block.links == [("Applies", 5, "global/delegation"), ("Applies", 6, "global/intent/delegation#coordinator")]


def test_reasons_sort_by_numeric_locations_including_route_positions() -> None:
    reasons = [
        Reason("adoption", "a", line, (("CAP-A", "f", "Applies", link),)) for line in (10, 2) for link in (11, 9)
    ]
    fields = [reason.fields() for reason in sorted(reasons)]
    assert [(item["line"], item["route"]) for item in fields] == [
        (2, "CAP-A@f#L9"),
        (2, "CAP-A@f#L11"),
        (10, "CAP-A@f#L9"),
        (10, "CAP-A@f#L11"),
    ]


def test_locator_keeps_exact_clause_and_recomputes_extent() -> None:
    item = _source("1. **Choice**: reversible means.\n   Protected result. Other means.\n2. **Next**: skip")
    passage = item.passage("#choice | Protected result.")
    assert (passage.start, passage.end, passage.text) == (2, 2, "Protected result.")
    with pytest.raises(ValueError, match="ambiguous clause"):
        item.passage("#choice | means.")


def test_heading_collisions_and_planned_rules() -> None:
    item = _source("## Same\nA\n## Same\nB\n1. **Later**: [planned] pending.\n")
    with pytest.raises(ValueError, match="ambiguous passage"):
        item.passage("#same")
    assert item.passage("#later").status == "planned"


@pytest.mark.parametrize(
    "fields",
    [
        "Choice: #abc\nScope: all",
        "Subject: safety\nChoice: #abc\nScope: all",
        "Subject: safety\nChoice: #abc\nBasis: owner",
        "Subject: safety\nOwning area: none\nOwning area: delivery\nScope: all\nApplies: global/safety",
    ],
)
def test_declaration_gaps(fields: str) -> None:
    (block,) = _source(fields).declarations
    assert block.problem
