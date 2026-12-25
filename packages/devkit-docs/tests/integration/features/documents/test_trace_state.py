"""The state of a Decision Outcome trace against the index (``SPEC-area-status-rollup-and-adr-traces`` AC-11). Fixture
IDs (CAP-A-x, ...) are plain test data."""

from __future__ import annotations

from pathlib import Path

import pytest
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex, outcome_traces, replacement, trace_state

CAP = "---\nid: {id}\ntitle: T\nsummary: S.\narea: a\nstatus: {status}\n---\n# [{id}] T\n\n## 3. Rules\n\n{rules}"
RULES = "1. **First**: one.\n2. **Second**: [planned] two.\n"
TRACES = """\
- Restated. → `CAP-A-x#first` (MUST)
- Landed slug. → CAP-A-x `#first` (planned, MUST)
- Landed title. → CAP-A-x (planned) rule "First" (MUST)
- Planned rule. → CAP-A-x (planned) rule "Second" (MUST)
- Unknown title. → CAP-A-x (planned) rule "Gone" (MUST)
- Landed draft. → `CAP-A-x` the **First** draft (MUST)
- Document only. → CAP-A-x (planned)
- Planned document. → CAP-A-p (planned)
- Missing document. → CAP-A-none (planned)
- Rule target. → RULE-some-rule (planned)
- Planned capability rule. → CAP-A-p `#first` (planned, MUST)
- Retired document. → CAP-A-r (planned)
"""


@pytest.fixture
def index(workspace: Path, write: Write) -> DocumentIndex:
    write("docs/behavior/capabilities/a/CAP-A-x.md", CAP.format(id="CAP-A-x", status="active", rules=RULES))
    write("docs/behavior/capabilities/a/CAP-A-p.md", CAP.format(id="CAP-A-p", status="planned", rules=RULES))
    write("docs/_archive/behavior/capabilities/a/CAP-A-r.md", CAP.format(id="CAP-A-r", status="retired", rules=RULES))
    return DocumentIndex.load(workspace)


@pytest.mark.contract("CAP-DOCS-document-model#trace-state")
def test_marked_and_drafted_traces_are_stale_only_once_everything_they_name_landed(index: DocumentIndex) -> None:
    traces = outcome_traces(f"## 4. Decision Outcome\n\n{TRACES}")
    assert [trace_state(index, trace) for trace in traces] == [
        "restated",
        "stale",
        "stale",
        "planned",
        "planned",
        "stale",
        "stale",
        "planned",
        "planned",
        "planned",
        "planned",
        "planned",
    ]


@pytest.mark.contract("CAP-DOCS-document-model#trace-state")
def test_the_replacement_is_the_backticked_trace(index: DocumentIndex) -> None:
    traces = outcome_traces(f"## Decision Outcome\n\n{TRACES}")
    assert replacement(index, traces[1]) == "→ `CAP-A-x#first` (MUST)"
    assert replacement(index, traces[5]) == "→ `CAP-A-x#first` (MUST)"
    assert replacement(index, traces[6]) == "→ `CAP-A-x`"
    (mixed,) = outcome_traces("## Decision Outcome\n\n- M. → `CAP-A-x#first` and CAP-A-none (planned)\n")
    assert trace_state(index, mixed) == "stale"
    assert replacement(index, mixed) == "→ `CAP-A-x#first`; CAP-A-none"


@pytest.mark.contract("CAP-DOCS-document-model#trace-state", "CAP-DOCS-document-model#explicit-rule-id")
def test_a_rule_with_an_explicit_id_is_found_by_its_name_and_reported_by_its_id(workspace: Path, write: Write) -> None:
    rules = "1. **장비 강화** {#equipment-upgrade}: one.\n2. **Named** {#pinned}: two.\n3. **보상**: no ID.\n"
    write("docs/behavior/capabilities/a/CAP-A-k.md", CAP.format(id="CAP-A-k", status="active", rules=rules))
    index = DocumentIndex.load(workspace)
    drafted, titled, by_fragment, by_derived, without_id = outcome_traces(
        "## Decision Outcome\n\n"
        "- D. → `CAP-A-k` the **장비 강화** draft (MUST)\n"
        '- T. → CAP-A-k (planned) rule "Named" (MUST)\n'
        "- F. → CAP-A-k `#equipment-upgrade` (planned, MUST)\n"
        "- S. → CAP-A-k `#named` (planned, MUST)\n"
        "- N. → `CAP-A-k` the **보상** draft (MUST)\n"
    )
    assert [trace_state(index, trace) for trace in (drafted, titled, by_fragment, by_derived, without_id)] == [
        "stale",
        "stale",
        "stale",
        "planned",
        "planned",
    ]
    assert replacement(index, drafted) == "→ `CAP-A-k#equipment-upgrade` (MUST)"
    assert replacement(index, titled) == "→ `CAP-A-k#pinned` (MUST)"


@pytest.mark.contract("CAP-DOCS-document-model#trace-state")
def test_a_name_matching_a_rule_whose_id_is_shared_stays_planned(workspace: Path, write: Write) -> None:
    rules = "1. **Foo bar**: one.\n2. **Foo-bar**: two.\n"
    write("docs/behavior/capabilities/a/CAP-A-d.md", CAP.format(id="CAP-A-d", status="active", rules=rules))
    index = DocumentIndex.load(workspace)
    (trace,) = outcome_traces("## Decision Outcome\n\n- D. → `CAP-A-d` the **Foo bar** draft (MUST)\n")
    assert trace_state(index, trace) == "planned"
