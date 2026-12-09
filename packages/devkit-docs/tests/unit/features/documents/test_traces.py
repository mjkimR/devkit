"""The Decision Outcome trace parser (``SPEC-area-status-rollup-and-adr-traces`` AC-10). Fixture IDs (CAP-A-x, ...)
are plain test data."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents import TraceTarget, outcome_traces

DECISION = """\
---
id: ADR-d
status: accepted
---
# [ADR-d] D

## 3. Considered Options

- An option. → `CAP-A-x#first` (MUST)

## 4. Decision Outcome

Chosen option: A. The Host → lead → child chain stays.

- Backticked rule. → `CAP-A-x#first` (MUST).
- Fragments after a plain ID. → CAP-A-x `#first` and `#second` (planned, MUST).
- Quoted titles over two lines.
  → CAP-A-x (planned) rules "First" and
  "Second" (MUST).
- Drafted names. → `CAP-A-x` the **First** and **Second** drafts (SHOULD)
- Section text. → `ARCH-01-x` §2.3 (MAY, MUST NOT); CAP-B-y (planned).
- Prose arrow only: Host → lead.
- A rule target. → RULE-some-rule (MUST)

```text
- Fenced. → `CAP-A-x#first` (MUST)
```

## 5. Consequences

- Later. → `CAP-A-x#first` (MUST)
"""


def _targets(index: int) -> tuple[TraceTarget, ...]:
    return outcome_traces(DECISION)[index].targets


@pytest.mark.contract("CAP-DOCS-document-model#outcome-traces", "CAP-DOCS-document-model#prose-arrows-ignored")
def test_only_decision_outcome_items_with_an_id_after_the_arrow_yield_traces() -> None:
    traces = outcome_traces(DECISION)
    assert [trace.item_line for trace in traces] == [15, 16, 17, 20, 21, 23]
    assert [trace.line for trace in traces] == [15, 16, 18, 20, 21, 23]
    assert [(trace.keyword, trace.planned) for trace in traces] == [
        ("MUST", False),
        ("MUST", True),
        ("MUST", True),
        ("SHOULD", False),
        ("MAY, MUST NOT", True),
        ("MUST", False),
    ]
    assert traces[2].text == 'CAP-A-x (planned) rules "First" and "Second" (MUST)'


@pytest.mark.contract("CAP-DOCS-document-model#outcome-traces")
def test_the_five_shapes_give_targets_fragments_titles_drafts_and_sections() -> None:
    assert _targets(0) == (TraceTarget("CAP-A-x", True, slugs=("first",)),)
    assert _targets(1) == (TraceTarget("CAP-A-x", False, slugs=("first", "second")),)
    assert _targets(2) == (TraceTarget("CAP-A-x", False, titles=("First", "Second")),)
    assert _targets(3) == (TraceTarget("CAP-A-x", True, drafts=("First", "Second")),)
    assert _targets(4) == (TraceTarget("ARCH-01-x", True, section="§2.3"), TraceTarget("CAP-B-y", False))
    assert _targets(5) == (TraceTarget("RULE-some-rule", False),)
    assert outcome_traces(DECISION)[3].drafted
    assert not outcome_traces(DECISION)[2].drafted


@pytest.mark.contract("CAP-DOCS-document-model#prose-arrows-ignored")
def test_no_section_no_traces_and_a_broken_frontmatter_none() -> None:
    assert outcome_traces("# Title\n\n- A clause. → `CAP-A-x#first` (MUST)\n") == []
    assert outcome_traces("---\nid: ADR-d\n## 4. Decision Outcome\n- A. → `CAP-A-x` (MUST)\n") == []
    nested = "## Decision Outcome\n\n1. Item. → `CAP-A-x#first` (MUST)\n   - Nested. → `CAP-A-x#second`\n"
    assert [target.slugs for trace in outcome_traces(nested) for target in trace.targets] == [("first",), ("second",)]


def test_trailing_prose_after_the_keyword_is_not_read_as_a_target() -> None:
    text = "## Decision Outcome\n\n- A. → `CAP-A-x#first` (MUST). See `ADR-other` for history.\n"
    (trace,) = outcome_traces(text)
    assert [target.document for target in trace.targets] == ["CAP-A-x"]
    assert trace.to_dict()["targets"] == [
        {"document": "CAP-A-x", "backticked": True, "slugs": ["first"], "titles": [], "drafts": [], "section": None}
    ]


@pytest.mark.contract("CAP-DOCS-document-model#outcome-traces")
def test_a_quoted_title_holding_an_id_stays_a_title() -> None:
    (trace,) = outcome_traces('## Decision Outcome\n\n- A. → CAP-A-x (planned) rule "Uses ADR-foo" (MUST)\n')
    assert trace.targets == (TraceTarget("CAP-A-x", False, titles=("Uses ADR-foo",)),)
