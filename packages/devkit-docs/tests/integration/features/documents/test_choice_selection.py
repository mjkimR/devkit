"""Mode-specific selection and physical evidence against the cart and refinement controls."""

from __future__ import annotations

from pathlib import Path

import pytest
from docs_support.types import Write

from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.repositories.choices import location, snapshot, source
from devkit_docs.features.documents.services.choices import ChoiceReader

SHOP = "docs/packages/shop"
CAP = "CAP-SHOP-cart"
SRC = "packages/shop/src/cart/total.py"
TEST = "packages/shop/tests/cart/total.py"
NAMESPACES = (Namespace("shop", "packages/shop"), Namespace("books", "packages/books"), Namespace("outer", "packages"))


def _select(
    workspace: Path,
    *paths: str,
    owner: str | None = None,
    mode: str | None = "adaptive",
    namespace: str | None = None,
    subject: str | None = None,
) -> ChoiceReader:
    index, texts = snapshot(workspace)
    documents = {doc.path: doc for doc in index.documents}
    sources = [
        item
        for path, text in texts.items()
        if (namespace is None or location(path)[0] in {namespace, "global"})
        and (item := source(path, text, documents.get(path)))
    ]
    reader = ChoiceReader(index, texts, sources)
    reader.select(owner, subject, None, namespace, mode=mode, paths=paths, namespaces=NAMESPACES)
    return reader


def _intent(
    write: Write,
    name: str,
    patterns: str,
    *,
    root: str = SHOP,
    subject: str = "",
    mode: str = "all",
    extra: str = "",
    basis: str = "owner",
    area: str = "sales",
) -> None:
    paths = f"paths: {patterns}\n" if patterns else ""
    write(
        f"{root}/direction/intents/{area}/{name}.md",
        f"---\ntitle: {name}\nsummary: Checkout\n{paths}---\n"
        f"Subject: {subject or name}\nOwning area: none\nScope: {mode}\nChoice: #priority\nBasis: {basis}\n{extra}\n"
        f"## Situation\nCheckout\n\n## Priority\n{name}\n\n## Left open\nMeans\n\n## Ask first\nLimits\n\n"
        "## Examples\nCustomer\n",
    )


def _feature(write: Write, body: str, name: str = CAP, extra: str = "") -> None:
    write(f"{SHOP}/behavior/capabilities/shop/{name}.md", f"---\nid: {name}\n{extra}---\n{body}\n")


def test_cart_combines_independent_routes_without_adding_consumers(workspace: Path, write: Write) -> None:
    _intent(write, "access", '["**"]', root="docs")
    _intent(write, "price", '["packages/shop/**"]')
    _intent(write, "cart", '["packages/shop/src/cart/**", "packages/shop/tests/cart/**"]', mode="adaptive")
    _intent(write, "other", '["**"]', mode="explicit")
    _feature(write, "Scope: adaptive\nApplies: shop/intent/cart")
    reader = _select(workspace, SRC, TEST, SRC, owner=CAP)
    assert not reader.problems
    assert {row.subject: sorted(reason.kind for reason in row.reasons) for row in reader.rows} == {
        "access": ["path", "path"],
        "price": ["path", "path"],
        "cart": ["adoption", "path", "path"],
    }
    assert {row.applicable_scope for row in reader.rows} == {"shop/adaptive"}
    assert {(consumer.subject, consumer.owner) for consumer in reader.consumers} == {("cart", CAP)}
    assert all("text" not in row.fields(False) and row.fields(True)["text"] == row.subject for row in reader.rows)
    assert {row.subject for row in _select(workspace, SRC, mode="explicit").rows} == {"access", "price", "other"}
    assert {row.subject for row in _select(workspace, SRC.replace("cart", "stock")).rows} == {"access", "price"}
    assert not _select(workspace, SRC).consumers
    missing = _select(workspace, SRC, owner="CAP-SHOP-missing")
    assert missing.problems and len(missing.rows) == 3


def test_root_membership_including_absent_files_and_hidden_roots(workspace: Path, write: Write) -> None:
    _intent(write, "access", '["**", "packages/*/src/cart/**"]', root="docs")
    _intent(write, "price", '["**"]')
    proposal = "docs/work/proposals/PROP-cart/"
    single = "docs/work/proposals/PROP-payment.md"
    spec = "specs/2026-12/20261226-cart/"
    unknown = "docs/work/proposals/PROP-unknown/"
    for path, name, namespace in (
        (proposal + "proposal.md", "PROP-cart", "shop"),
        (single, "PROP-payment", "shop"),
        (spec + "spec.md", "SPEC-cart", "shop"),
        (unknown + "proposal.md", "PROP-unknown", "unknown"),
    ):
        write(path, f"---\nid: {name}\nnamespace: {namespace}\n---\n")
    shop = {
        SRC,
        proposal + "proposal.md",
        proposal + "notes.txt",
        single,
        spec + "spec.md",
        spec + "x.py",
        SHOP + "/new.md",
    }
    global_files = {"specs/2026-12/feedback/example.md", unknown + "support.md", "README.md"}
    books = SRC.replace("shop", "books")
    reader = _select(workspace, *shop, *global_files, books)
    assert not reader.problems
    assert {(row.subject, row.applicable_scope): {reason.file for reason in row.reasons} for row in reader.rows} == {
        ("access", "shop/adaptive"): shop,
        ("access", "global/adaptive"): global_files,
        ("access", "books/adaptive"): {books},
        ("price", "shop/adaptive"): shop,
    }
    assert sum(len(row.reasons) for row in reader.rows) == 2 * len(shop) + len(global_files) + 3
    hidden = _select(workspace, books, namespace="shop")
    assert any("--namespace books" in problem for problem in hidden.problems)
    (row,) = hidden.rows
    assert (row.applicable_scope, row.subject) == ("global/adaptive", "access")


def test_path_evidence_and_invalid_siblings(workspace: Path, write: Write) -> None:
    _intent(write, "cart", '["**", "a**", 2, "**"]')
    _intent(write, "empty", "[]")
    _intent(write, "bad", "not-a-list")
    _intent(write, "lost", '["**"]', basis="ADR-lost")
    _intent(write, "duplicate", '["**"]')
    _intent(write, "duplicate", '["**"]', area="delivery")
    reader = _select(workspace, SRC)
    (row,) = reader.rows
    assert row.subject == "cart"
    assert [reason.fields()["index"] for reason in sorted(row.reasons)] == [0, 3]
    for gap in ("paths[1]", "paths[2]", "empty.md", "bad.md", "ADR-lost", "duplicate owner"):
        assert any(gap in problem for problem in reader.problems)


def test_adoption_routes_keep_duplicate_links_and_filter_every_mode(workspace: Path, write: Write) -> None:
    _intent(write, "cart", "")
    _intent(write, "other", "", mode="explicit")
    _feature(
        write,
        "Scope: all\nApplies: CAP-SHOP-shared\nApplies: CAP-SHOP-shared\n\nScope: explicit\nApplies: shop/intent/other",
    )
    _feature(
        write,
        "Scope: adaptive\nApplies: shop/intent/cart\n\nScope: explicit\nApplies: shop/intent/other",
        "CAP-SHOP-shared",
    )
    reader = _select(workspace, owner=CAP)
    assert not reader.problems
    (row,) = reader.rows
    assert row.subject == "cart"
    assert len(row.reasons) == 2
    assert {reason.route[0][-1] for reason in row.reasons} == {5, 6}
    assert {reason.route[1][0] for reason in row.reasons} == {"CAP-SHOP-shared"}
    legacy = _select(workspace, owner="CAP-SHOP-shared", mode=None)
    assert legacy.rows and all("reasons" not in row.fields(False) for row in legacy.rows)
    assert {r.subject for r in _select(workspace, owner=CAP, mode="explicit").rows} == {"other"}


@pytest.mark.parametrize("owner", [None, CAP, "CAP-SHOP-other"])
def test_path_refinement_requires_same_feature_and_mode(workspace: Path, write: Write, owner: str | None) -> None:
    _intent(write, "access", '["**"]', root="docs")
    _intent(write, "local", '["**"]', subject="access", extra="Refines: global/intent/access#priority\nWithin: order\n")
    _feature(write, "Scope: all\nApplies: global/intent/access#priority")
    _feature(write, "Scope: explicit\nApplies: global/intent/access#priority", "CAP-SHOP-other")
    reader = _select(workspace, SRC, owner=owner)
    assert any(row.source_scope == "global" for row in reader.rows)
    if owner == "CAP-SHOP-other":
        assert reader.problems and len(reader.rows) == 1
        assert not reader.consumers
    else:
        assert not reader.problems
        (local,) = [r for r in reader.rows if r.source_scope == "shop"]
        assert {r.kind for r in local.reasons} == {"path", "refinement"}
        assert all(reason.route[0][0] == CAP for reason in local.reasons)
        assert {c.source_scope for c in reader.consumers} == {"global"}
    _feature(write, "Scope: all\nApplies: shop/intent/local")
    invalid = _select(workspace, SRC, owner=owner)
    assert invalid.problems and {r.source_scope for r in invalid.rows} == {"global"}


@pytest.mark.parametrize("within", ["", "Within: order\n"])
def test_path_only_keeps_each_parent_basis_even_on_invalid_refinement(
    workspace: Path, write: Write, within: str
) -> None:
    write(
        "docs/direction/intents/app/access.md",
        "Subject: access\nOwning area: none\nScope: all\nChoice: #priority\nBasis: shared\n\n"
        "Subject: access\nScope: adaptive\nChoice: #priority\nBasis: dedicated\n\n"
        "## Priority\nKeyboard access\n",
    )
    _feature(write, "Scope: all\nApplies: global/intent/access#priority")
    _intent(write, "local", '["**"]', subject="access", extra="Refines: global/intent/access#priority\n" + within)
    reader = _select(workspace, SRC)
    (parent,) = [row for row in reader.rows if row.source_scope == "global"]
    assert {r.basis.split(" / ")[0] for r in parent.reasons} == {"shared", "dedicated"}
    assert all(reason.kind == "adoption" for reason in parent.reasons)
    assert any("conflicting overlapping bases" in problem for problem in reader.problems)
    assert any("Within" in problem for problem in reader.problems) == (not within)
    assert len(reader.rows) == (2 if within else 1)
    other = _select(workspace, owner=CAP, mode="explicit")
    assert not any("conflicting overlapping bases" in problem for problem in other.problems)
    (shared,) = [row for row in other.rows if row.source_scope == "global"]
    assert len(shared.reasons) == 1


def test_mode_selector_and_typed_link_positions(workspace: Path, write: Write) -> None:
    _intent(write, "independent", "")
    write(
        "docs/direction/invariants/sales/INV-sales.md",
        "Subject: sales\nOwning area: sales\nScope: all\nChoice: #shared\nBasis: owner\n\n## Shared\nValue\n",
    )
    _feature(write, "", extra="invariants: [INV-sales, INV-sales]\n")
    reader = _select(workspace, owner=CAP)
    assert not reader.problems
    (adopted,) = reader.rows
    assert {reason.route[0][-1] for reason in adopted.reasons} == {0, 1}
    (row,) = _select(workspace, subject="independent").rows
    assert row.applicable_scope == "shop/adaptive"
    (reason,) = row.reasons
    assert reason.kind == "selector"
    assert not _select(workspace, SRC).rows


@pytest.mark.parametrize("owner", [None, CAP])
def test_current_refinement_needs_a_current_route(workspace: Path, write: Write, owner: str | None) -> None:
    _intent(write, "access", '["**"]', root="docs")
    _intent(write, "local", '["**"]', subject="access", extra="Refines: global/intent/access#priority\nWithin: order\n")
    parent = "Scope: all\nApplies: global/intent/access#priority"
    _feature(write, parent, extra="status: planned\n")
    planned = _select(workspace, SRC, owner=owner)
    assert any("current adoption" in warning for warning in planned.problems)
    (project,) = planned.rows
    assert {(r.kind, r.status) for r in project.reasons} == {("path", "active"), ("adoption", "planned")}

    _feature(write, parent, name="CAP-SHOP-future", extra="status: planned\n")
    _feature(write, "Scope: all\nApplies: CAP-SHOP-future")
    indirect = _select(workspace, SRC, owner=CAP)
    assert {row.source_scope for row in indirect.rows} == {"global"}
    assert any("current adoption" in warning for warning in indirect.problems)
    _feature(write, parent + "\nApplies: CAP-SHOP-future")
    mixed = _select(workspace, SRC, owner=owner)
    (local,) = [row for row in mixed.rows if row.source_scope == "shop"]
    assert {reason.status for reason in local.reasons} == {"active"}
    assert not any("CAP-SHOP-future" in str(reason.route) for reason in local.reasons)
    (project,) = [row for row in mixed.rows if row.source_scope == "global"]
    assert {r.fields()["status"] for r in project.reasons if r.kind == "adoption"} == {"active", "planned"}


def test_owner_needs_current_adoption_through_every_intermediate(workspace: Path, write: Write) -> None:
    _intent(write, "access", "", root="docs")
    _intent(write, "local", "", subject="access", extra="Refines: global/intent/access#priority\nWithin: order\n")
    parent = "Scope: adaptive\nApplies: global/intent/access#priority"
    _feature(write, parent, "CAP-SHOP-shared", extra="status: planned\n")
    _feature(write, "Scope: adaptive\nApplies: CAP-SHOP-shared\nApplies: shop/intent/local")

    legacy = _select(workspace, owner=CAP, mode=None)
    assert any(row.source_scope == "global" for row in legacy.rows)
    assert all("reasons" not in row.fields(False) for row in legacy.rows)

    explained = _select(workspace, owner=CAP, mode="adaptive")
    assert any("current adoption" in issue for issue in explained.problems)
    (project,) = explained.rows
    assert project.source_scope == "global"
    assert {(reason.kind, reason.status) for reason in project.reasons} == {("adoption", "planned")}

    _feature(write, parent, "CAP-SHOP-shared", extra="status: active\n")
    current = _select(workspace, owner=CAP, mode="adaptive")
    assert not current.problems
    assert {row.source_scope for row in current.rows} == {"global", "shop"}
