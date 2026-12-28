"""The kind definition table: one row per ``Kind`` member, and the ID grammar built from it."""

from __future__ import annotations

from dataclasses import replace

import pytest

from devkit_docs.features.documents import (
    LIVING_SPEC_STATUSES,
    TERMINAL_STATUSES,
    FormatScope,
    Kind,
    KindTableError,
    definition,
    definitions,
    kind_of,
    living_status,
)
from devkit_docs.features.documents.models import ids, kinds
from devkit_docs.features.documents.models.kinds import ROWS, Layout, Summary, by_prefix, relation_prefixes, validate
from devkit_docs.features.documents.repositories import memo


def test_the_table_holds_one_row_per_member_in_enum_order() -> None:
    assert [row.kind for row in definitions()] == list(Kind)
    assert all(definition(kind).kind is kind for kind in Kind)


def test_the_id_grammar_keeps_its_values() -> None:
    assert list(ids.PREFIXES.items()) == [
        ("CAP", Kind.CAPABILITY),
        ("UC", Kind.USECASE),
        ("UX", Kind.UX),
        ("ARCH", Kind.ARCHITECTURE),
        ("ADR", Kind.DECISION),
        ("PROP", Kind.PROPOSAL),
        ("PADR", Kind.PROPOSAL_DECISION),
        ("SPEC", Kind.SPEC),
        ("PLAN", Kind.PLAN),
        ("TASKS", Kind.TASKS),
        ("REC", Kind.RECONCILE),
        ("FB", Kind.FEEDBACK),
        ("MAT", Kind.MATERIAL),
        ("MS", Kind.MILESTONE),
        ("DESIGN", Kind.DESIGN),
        ("DOMAIN", Kind.DOMAIN),
        ("OPS", Kind.OPERATIONS),
        ("INV", Kind.INVARIANT),
        ("KN", Kind.KNOWLEDGE),
    ]
    assert (
        ids.ID_SOURCE
        == r"(?:CAP|UC|UX|ARCH|ADR|PROP|PADR|SPEC|PLAN|TASKS|REC|FB|MAT|MS|DESIGN|DOMAIN|OPS|INV(?=-[0-9_]*[A-Za-z])|KN)-[A-Za-z0-9][A-Za-z0-9_-]*"
    )
    assert kind_of("UX-login") is Kind.UX
    assert kind_of("MS-roadmap") is Kind.MILESTONE and kind_of("XX-a") is None and kind_of("MS-") is None
    assert {
        Kind.FEEDBACK: frozenset({"resolved", "promoted", "dismissed", "forwarded"}),
        Kind.DECISION: frozenset({"superseded"}),
        Kind.PROPOSAL: frozenset({"rejected"}),
        Kind.CAPABILITY: frozenset({"retired"}),
        Kind.USECASE: frozenset({"retired"}),
        Kind.UX: frozenset({"retired"}),
        Kind.ARCHITECTURE: frozenset({"retired"}),
        Kind.DESIGN: frozenset({"retired"}),
        Kind.DOMAIN: frozenset({"retired"}),
        Kind.OPERATIONS: frozenset({"retired"}),
        Kind.INVARIANT: frozenset({"retired"}),
    } == TERMINAL_STATUSES


def test_the_rows_keep_each_kind_fact() -> None:
    def kinds_where(predicate) -> set[Kind]:
        return {row.kind for row in definitions() if predicate(row)}

    assert kinds_where(lambda row: row.living_spec) == {
        Kind.CAPABILITY,
        Kind.USECASE,
        Kind.UX,
        Kind.ARCHITECTURE,
        Kind.DESIGN,
        Kind.DOMAIN,
        Kind.OPERATIONS,
        Kind.INVARIANT,
    }
    assert {row.kind: row.layout for row in definitions() if row.layout is not Layout.FLAT} == {
        Kind.CAPABILITY: Layout.AREA,
        Kind.USECASE: Layout.AREA,
        Kind.UX: Layout.AREA,
        Kind.DESIGN: Layout.AREA_BUNDLE,
        Kind.DOMAIN: Layout.AREA,
        Kind.INVARIANT: Layout.AREA,
        Kind.KNOWLEDGE: Layout.TOPIC,
    }
    assert {row.kind: row.layout_anchor for row in definitions() if row.layout_anchor} == {Kind.DESIGN: "design.md"}
    assert kinds_where(lambda row: row.area_scoped) == {
        Kind.CAPABILITY,
        Kind.USECASE,
        Kind.UX,
        Kind.DESIGN,
        Kind.DOMAIN,
        Kind.INVARIANT,
    }
    assert kinds_where(lambda row: row.rules) == {Kind.CAPABILITY, Kind.INVARIANT}
    assert kinds_where(lambda row: row.entrypoints) == {Kind.CAPABILITY, Kind.USECASE, Kind.DESIGN}
    assert {row.prefix for row in definitions() if row.heading_token} == {
        "SPEC", "PLAN", "TASKS", "REC", "ADR", "FB", "CAP", "UC", "UX", "ARCH", "MS", "DESIGN", "DOMAIN", "OPS", "INV", "KN",
    }  # fmt: skip
    assert kinds_where(lambda row: row.summary is Summary.ALWAYS) == {
        Kind.CAPABILITY, Kind.USECASE, Kind.UX, Kind.DECISION, Kind.ARCHITECTURE, Kind.MILESTONE, Kind.DESIGN, Kind.DOMAIN, Kind.OPERATIONS, Kind.INVARIANT, Kind.KNOWLEDGE,
    }  # fmt: skip
    assert {row.kind: row.anchor for row in definitions() if row.summary is Summary.ANCHOR} == {
        Kind.PROPOSAL: "proposal.md",
        Kind.SPEC: "spec.md",
    }
    living = {row.kind for row in definitions() if row.living_spec}
    assert {row.kind: row.default_status for row in definitions() if row.default_status != "draft"} == {
        Kind.FEEDBACK: "open",
        Kind.MILESTONE: "planned",
        Kind.KNOWLEDGE: "",
        **dict.fromkeys(living, "planned"),
    }
    assert relation_prefixes() == {
        "usecases": "UC-",
        "related_usecases": "UC-",
        "capabilities": "CAP-",
        "related_capabilities": "CAP-",
        "spec": "SPEC-",
        "plan": "PLAN-",
        "proposals": "PROP-",
        "depends_on": "MS-",
        "related_designs": "DESIGN-",
        "related_domains": "DOMAIN-",
        "related_operations": "OPS-",
        "invariants": "INV-",
        "related": "KN-",
    }


@pytest.mark.parametrize(
    ("layout", "area_scoped", "bundled"),
    [
        (Layout.FLAT, False, False),
        (Layout.AREA, True, False),
        (Layout.AREA_BUNDLE, True, True),
        (Layout.TOPIC, False, False),
    ],
)
def test_area_scoping_is_derived_from_the_layout(layout: Layout, area_scoped: bool, bundled: bool) -> None:
    row = replace(ROWS[0], layout=layout, layout_anchor="x.md" if bundled else "")
    assert (row.area_scoped, row.bundled) == (area_scoped, bundled)
    for row in definitions():
        assert row.area_scoped == (row.layout in {Layout.AREA, Layout.AREA_BUNDLE})
        assert row.bundled == bool(row.layout_anchor)
    # The layout anchor is independent of the summary anchor: a design keeps an always-required summary.
    design = definition(Kind.DESIGN)
    assert (design.layout_anchor, design.summary, design.anchor) == ("design.md", Summary.ALWAYS, "")


def test_by_prefix_reads_the_prefix_before_the_first_dash() -> None:
    assert by_prefix("MS--odd") is definition(Kind.MILESTONE)
    assert by_prefix("FB-x") is definition(Kind.FEEDBACK)
    assert by_prefix("MS") is None and by_prefix("MSX-a") is None


@pytest.mark.parametrize(
    ("rows", "fragment"),
    [
        (ROWS[:-1], "missing: knowledge"),
        ((ROWS[1], ROWS[0], *ROWS[2:]), "enum order"),
        ((*ROWS, ROWS[-1]), "enum order"),
        ((replace(ROWS[0], prefix="UC"), *ROWS[1:]), "prefix 'UC'"),
        ((replace(ROWS[0], prefix="cap"), *ROWS[1:]), "prefix 'cap'"),
        ((replace(ROWS[0], relation_fields=("plan",)), *ROWS[1:]), "relation field 'plan'"),
        ((replace(ROWS[0], summary=Summary.ANCHOR), *ROWS[1:]), "anchor file"),
        ((replace(ROWS[0], anchor="x.md"), *ROWS[1:]), "anchor file"),
        ((replace(ROWS[0], directory=""), *ROWS[1:]), "needs a directory"),
        ((replace(ROWS[0], layout=Layout.AREA_BUNDLE), *ROWS[1:]), "layout anchor"),
        ((replace(ROWS[0], layout_anchor="x.md"), *ROWS[1:]), "layout anchor"),
        ((*ROWS[:6], replace(ROWS[6], layout=Layout.AREA), *ROWS[7:]), "needs a directory"),
    ],
    ids=[
        "missing",
        "reordered",
        "extra",
        "duplicate-prefix",
        "lower-prefix",
        "shared-field",
        "anchorless",
        "anchor",
        "directory",
        "bundle-without-anchor",
        "layout-anchor-without-bundle",
        "area-without-directory",
    ],
)
def test_an_inconsistent_table_is_refused(rows, fragment: str) -> None:
    with pytest.raises(KindTableError, match=fragment):
        validate(rows)


def test_a_kind_without_a_row_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(kinds, "_TABLE", ROWS[:-1])
    with pytest.raises(KindTableError, match="knowledge has no row"):
        definition(Kind.KNOWLEDGE)


def test_the_parse_memo_fingerprint_covers_the_table() -> None:
    assert "devkit_docs.features.documents.models.kinds" in memo.fingerprint_modules()


@pytest.mark.contract("CAP-DOCS-document-model#living-spec-status", "CAP-DOCS-document-model#terminal-statuses")
def test_every_living_spec_kind_shares_one_status_vocabulary() -> None:
    living = [row for row in definitions() if row.living_spec]
    assert {row.kind for row in living} == {
        Kind.CAPABILITY, Kind.USECASE, Kind.UX, Kind.ARCHITECTURE, Kind.DESIGN, Kind.DOMAIN, Kind.OPERATIONS, Kind.INVARIANT,
    }  # fmt: skip
    assert LIVING_SPEC_STATUSES == ("planned", "active", "retired")
    for row in living:
        assert row.terminal_statuses == frozenset({"retired"}), row.kind
        assert row.default_status == "planned", row.kind
        assert row.format_scope is FormatScope.EVERY_ROOT, row.kind
    assert living_status("  Retired ") == "retired"
    assert living_status(None) is None and living_status(3) is None
