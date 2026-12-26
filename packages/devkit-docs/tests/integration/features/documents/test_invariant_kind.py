"""The invariant document kind through the real index, CLI and rules: identity, rule IDs, support files and
the ``invariants`` relation. ``features/evidence/test_invariant_rules.py`` covers evidence and lookups."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_agt.features.rules.models.contracts import Rule
from devkit_agt.features.rules.services.testing import check, write_files
from devkit_dist.cli import cli

from devkit_docs.features.documents import DocumentIndex, Kind
from devkit_docs.features.documents.models.ids import is_id
from devkit_docs.features.governance.usecases.capability_rule_ids import CapabilityRuleIdsRule
from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule
from devkit_docs.features.governance.usecases.document_summary import DocumentSummaryRule
from devkit_docs.features.governance.usecases.id_convention import IdConventionRule
from devkit_docs.features.governance.usecases.spec_format import SpecFormatRule

INV_PATH = "docs/direction/invariants/shop/INV-order-owner.md"
CAP_PATH = "docs/behavior/capabilities/shop/CAP-SHOP-orders.md"
PACKAGE_PATH = "docs/packages/api/direction/invariants/shop/INV-api-token.md"
INV = """---
id: INV-order-owner
title: Order ownership
status: active
summary: "Who owns an order and how ownership changes."
area: shop
---
# [INV-order-owner] Order ownership

1. **One owner**: An order MUST have at most one owner.
2. **Release**: [planned] WHEN the owner closes, the order MUST return
   to the queue.
"""
CAP = """---
id: CAP-SHOP-orders
title: Orders
status: active
summary: "Takes and releases orders."
area: shop
usecases: []
invariants: [INV-order-owner]
---
# [CAP-SHOP-orders] Orders

1. **Refusal code**: A refused order MUST exit `2`, following `INV-order-owner#one-owner`.
"""
FILES = {
    INV_PATH: INV,
    CAP_PATH: CAP,
    PACKAGE_PATH: INV.replace("INV-order-owner", "INV-api-token"),
    ".devkit/config.toml": '[[tool.docs.namespaces]]\nname = "api"\npath = "packages/api"\n',
}
RULES = (
    IdConventionRule(),
    SpecFormatRule(),
    DocumentSummaryRule(),
    DocumentReferenceRule(),
    CapabilityRuleIdsRule(),
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    write_files(tmp_path, FILES)
    return tmp_path


def docs(root: Path, *args: str) -> Result:
    return CliRunner().invoke(cli, ["docs", *args, "-w", str(root)])


def data(root: Path, *args: str) -> dict:
    result = docs(root, *args, "--format", "json")
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)


def messages(rule: Rule, root: Path, path: str, content: str) -> list[str]:
    return [v.message for v in check(rule, root, {path: content}) if v.file == path]


def test_the_kind_is_listed_resolved_searched_and_accepted_in_both_docs_roots(project: Path) -> None:
    listed = data(project, "list", "invariant", "--all-namespaces")["documents"]
    assert {(d["id"], d["kind"]) for d in listed} == {
        ("INV-order-owner", "invariant"),
        ("INV-api-token", "invariant"),
    }
    assert data(project, "resolve", "INV-order-owner")["documents"][0]["path"] == INV_PATH
    found = docs(project, "search", "INV-order-owner", "--mode", "lexical")
    assert found.exit_code == 0 and INV_PATH in found.stdout
    for rule in RULES:
        assert not check(rule, project)


@pytest.mark.parametrize(
    ("rule", "path", "content", "fragment"),
    [
        (
            IdConventionRule(),
            "docs/direction/invariants/INV-flat.md",
            INV,
            "must be stored at docs/direction/invariants/{area}/INV-",
        ),
        (IdConventionRule(), INV_PATH, INV.replace("area: shop", "area: x"), 'requires "shop"'),
        (SpecFormatRule(), INV_PATH, INV.replace("status: active", "status: draft"), "status 'draft'"),
        (DocumentSummaryRule(), INV_PATH, INV.replace("summary:", "note:"), "has no summary"),
    ],
    ids=["path", "area", "status", "summary"],
)
def test_the_living_spec_checks_apply(project: Path, rule: Rule, path: str, content: str, fragment: str) -> None:
    assert any(fragment in message for message in messages(rule, project, path, content))


@pytest.mark.contract("CAP-DOCS-document-model#rule-population", "CAP-DOCS-document-lookup#resolved-rules")
def test_rule_ids_are_parsed_resolved_and_cited(project: Path) -> None:
    document, rule, _ = DocumentIndex.load(project).lookup_rule("INV-order-owner#release")
    assert (document.kind, rule.marker, rule.line, rule.end_line) == (Kind.INVARIANT, "planned", 11, 12)
    resolved = docs(project, "resolve", "INV-order-owner#one-owner")
    assert resolved.exit_code == 0 and f"path={INV_PATH} line=10" in resolved.stdout
    incoming = docs(project, "refs", "INV-order-owner#one-owner", "--direction", "in")
    assert incoming.exit_code == 0 and "CAP-SHOP-orders" in incoming.stdout
    stale = CAP.replace("#one-owner", "#gone")
    assert messages(DocumentReferenceRule(), project, CAP_PATH, stale) == ["INV-order-owner declares no rule gone"]


@pytest.mark.contract("CAP-GOV-spec-rules#shared-slug", "CAP-GOV-spec-rules#scope")
def test_the_rule_id_check_covers_invariant_documents(project: Path) -> None:
    shared = INV.replace("**Release**", "**One owner**")
    assert messages(CapabilityRuleIdsRule(), project, INV_PATH, shared) == [
        "rule ID INV-order-owner#one-owner is shared with the rule at line 11",
        "rule ID INV-order-owner#one-owner is shared with the rule at line 10",
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#invariant-relation")
@pytest.mark.parametrize(
    ("value", "message"),
    [
        ("[INV-gone]", "no document has the ID INV-gone"),
        ("[CAP-SHOP-orders]", "invariants takes INV- IDs, got CAP-SHOP-orders"),
        ("INV-order-owner", "invariants must be a list of IDs"),
    ],
)
def test_an_invariants_item_must_resolve_to_an_invariant_document(project: Path, value: str, message: str) -> None:
    content = CAP.replace("[INV-order-owner]", value, 1).replace("following `INV-order-owner#one-owner`", "always")
    assert messages(DocumentReferenceRule(), project, CAP_PATH, content) == [message]


@pytest.mark.contract("CAP-DOCS-document-model#followed-invariants")
def test_the_relation_is_one_way_and_only_on_capabilities(project: Path) -> None:
    content = INV.replace("area: shop\n", "area: shop\ninvariants: [INV-api-token]\n")
    assert messages(DocumentReferenceRule(), project, INV_PATH, content) == ["invariants is valid only on capabilities"]


@pytest.mark.parametrize("value", ["INV-1001", "INV-2024-05", "INV-1_0"])
def test_a_number_after_the_prefix_is_no_id(project: Path, value: str) -> None:
    content = CAP + f"\nSee `{value}`, [{value}] and `{value}#one-owner`.\n"
    for rule in RULES:
        assert messages(rule, project, CAP_PATH, content) == []
    assert not is_id(value)
    assert messages(DocumentReferenceRule(), project, CAP_PATH, content.replace(value, "INV-ACME-7", 1)) == [
        "no document has the ID INV-ACME-7"
    ]


def test_an_invoice_number_names_no_document(project: Path) -> None:
    path = "docs/direction/invariants/shop/INV-1001.md"
    found = messages(IdConventionRule(), project, path, INV.replace("INV-order-owner", "INV-1001"))
    assert any("must be stored at" in message for message in found)


SUPPORT = INV_PATH.removesuffix(".md")


@pytest.mark.contract("CAP-DOCS-document-model#invariant-support")
@pytest.mark.parametrize("name", ["model/model.toml", "model/A.tla", "model/deep/record.json", "notes.txt"])
def test_every_file_beside_the_document_is_support(project: Path, name: str) -> None:
    assert messages(IdConventionRule(), project, f"{SUPPORT}/{name}", "text\n") == []


@pytest.mark.contract("CAP-GOV-spec-rules#invariant-path")
@pytest.mark.parametrize(
    ("path", "fragment"),
    [
        ("docs/direction/invariants/shop/INV-gone/model/A.tla", "no eligible canonical parent"),
        ("docs/direction/invariants/shop/A.tla", "fits no INV document or support path"),
        ("docs/direction/invariants/INV-order-owner/model/A.tla", "same-kind canonical parent"),
        ("docs/direction/invariants/shop/1001/A.tla", "same-kind canonical parent"),
    ],
    ids=["orphan", "stray", "flat", "unnamed"],
)
def test_a_file_that_fits_no_path_is_reported(project: Path, path: str, fragment: str) -> None:
    [message] = messages(IdConventionRule(), project, path, "text\n")
    assert fragment in message


def test_markdown_support_has_no_id_and_names_its_document(project: Path) -> None:
    path = f"{SUPPORT}/model/notes.md"
    assert messages(IdConventionRule(), project, path, "# Notes\n\nBounds of INV-order-owner.\n") == []
    assert "must be ID-free" in messages(IdConventionRule(), project, path, INV)[0]
    assert "must name its canonical parent" in messages(IdConventionRule(), project, path, "# Notes\n")[0]


@pytest.mark.contract("CAP-DOCS-document-model#archive-moves")
def test_a_retired_document_moves_with_its_support(project: Path) -> None:
    archived = INV_PATH.replace("docs/", "docs/_archive/")
    retired = INV.replace("status: active", "status: retired").replace("INV-order-owner", "INV-old-owner")
    path = archived.replace("INV-order-owner", "INV-old-owner")
    write_files(project, {path: retired, f"{path.removesuffix('.md')}/model/A.tla": "text\n"})
    assert not check(IdConventionRule(), project)
    current = messages(IdConventionRule(), project, INV_PATH, INV.replace("status: active", "status: retired"))
    assert current == [f'Status "retired" requires the archive: expected {archived}']
