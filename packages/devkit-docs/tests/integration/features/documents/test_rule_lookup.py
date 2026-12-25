"""``devkit docs resolve`` and ``refs`` for capability rule IDs (``SPEC-capability-rule-ids`` AC-05 to AC-07,
``SPEC-capability-rule-ids-non-ascii`` AC-01 and AC-02)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

from devkit_docs.base.errors import DuplicateRuleError, UnresolvedIdError, UnresolvedRuleError
from devkit_docs.features.documents import DocumentIndex

CAP = "docs/behavior/capabilities/a/CAP-A-x.md"
_RULES = (
    "# [CAP-A-x] X\n"  # line 7
    "\n"
    "## 3. Rules\n"
    "1. **Some Rule**: cites `UC-c`\n"  # line 10
    "   and `UC-c` again.\n"
    "2. **Other**: cites `UC-d`.\n"
)


def _doc(document_id: str, body: str = "", **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {document_id}\n{header}---\n{body}"


def _docs(*args: str, workspace: Path) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(workspace)])


@pytest.fixture
def rules(workspace: Path, write: Write) -> Path:
    write(CAP, _doc("CAP-A-x", _RULES, status="active", area="a", aliases="[CAP-A-old]"))
    write(
        "docs/behavior/capabilities/a/CAP-A-dup.md",
        _doc("CAP-A-dup", "1. **Twice**: a\n2. **twice.** b\n", status="active"),
    )
    write("docs/behavior/usecases/a/UC-a.md", _doc("UC-a", "`CAP-A-x#some-rule` `CAP-A-x#some-rule` `CAP-A-x#other`\n"))
    write("docs/behavior/usecases/a/UC-b.md", _doc("UC-b", "[CAP-A-old#some-rule]\n"))
    write("docs/behavior/usecases/a/UC-c.md", _doc("UC-c", status="active"))
    write("docs/behavior/usecases/a/UC-d.md", _doc("UC-d", status="active"))
    return workspace


_LINE = f'[CAP_RULE: CAP-A-x#some-rule document=CAP-A-x document_status=active path={CAP} line=10 name="Some Rule"'


@pytest.mark.contract("CAP-DOCS-document-lookup#resolved-rules")
def test_resolve_prints_rules_and_documents_in_argument_order(rules: Path) -> None:
    result = _docs("resolve", "CAP-A-x#some-rule", "UC-a", "CAP-A-old#some-rule", workspace=rules)
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        f"{_LINE}]",
        "[DOCUMENT: UC-a kind=usecase status=- path=docs/behavior/usecases/a/UC-a.md]",
        f"{_LINE} alias=CAP-A-old]",
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#resolved-rules")
def test_resolve_json_has_a_rules_array(rules: Path) -> None:
    result = _docs("resolve", "CAP-A-old#some-rule", "UC-a", "--format", "json", workspace=rules)
    payload = json.loads(result.stdout)
    assert result.exit_code == 0
    assert [d["id"] for d in payload["documents"]] == ["UC-a"]
    assert payload["rules"] == [
        {
            "id": "CAP-A-x#some-rule",
            "document": "CAP-A-x",
            "slug": "some-rule",
            "name": "Some Rule",
            "path": CAP,
            "line": 10,
            "document_status": "active",
            "alias": "CAP-A-old",
        }
    ]
    assert payload["errors"] == [] and payload["notices"] == []


@pytest.mark.parametrize(
    ("written", "code"),
    [
        ("CAP-A-x#missing", "DOCS_RULE_UNRESOLVED"),
        ("CAP-A-x#Some-Rule", "DOCS_RULE_UNRESOLVED"),
        ("CAP-A-x#", "DOCS_RULE_UNRESOLVED"),
        ("CAP-A-dup#twice", "DOCS_RULE_DUPLICATE"),
        ("CAP-A-none#some-rule", "DOCS_ID_UNRESOLVED"),
    ],
)
@pytest.mark.contract(
    "CAP-DOCS-document-lookup#resolve-errors",
    "CAP-DOCS-document-lookup#refs-errors",
    "CAP-DOCS-document-model#rule-resolution",
)
def test_rule_lookup_errors_exit_2(rules: Path, written: str, code: str) -> None:
    resolved = _docs("resolve", "UC-a", written, workspace=rules)
    assert resolved.exit_code == 2
    assert resolved.stdout.startswith("[DOCUMENT: UC-a ")
    assert f"({code})" in resolved.stderr
    as_json = json.loads(_docs("resolve", written, "--format", "json", workspace=rules).stdout)
    assert [error["code"] for error in as_json["errors"]] == [code]
    referenced = _docs("refs", written, workspace=rules)
    assert referenced.exit_code == 2 and referenced.stdout == ""
    assert f"({code})" in referenced.stderr


@pytest.mark.contract("CAP-DOCS-document-model#rule-resolution")
def test_a_duplicate_rule_names_every_rule_line(rules: Path) -> None:
    with pytest.raises(DuplicateRuleError) as raised:
        DocumentIndex.load(rules).lookup_rule("CAP-A-dup#twice")
    assert list(raised.value.target_files) == [
        "docs/behavior/capabilities/a/CAP-A-dup.md:5",
        "docs/behavior/capabilities/a/CAP-A-dup.md:6",
    ]


@pytest.mark.contract("CAP-DOCS-document-model#rule-resolution", "CAP-DOCS-document-model#rule-citations")
def test_the_index_resolves_a_rule_through_a_document_alias(rules: Path) -> None:
    index = DocumentIndex.load(rules)
    document, rule, alias = index.lookup_rule("CAP-A-old#some-rule")
    assert (document.id, rule.slug, rule.line, rule.end_line, alias) == ("CAP-A-x", "some-rule", 10, 11, "CAP-A-old")
    with pytest.raises(UnresolvedRuleError):
        index.lookup_rule("CAP-A-x#nope")
    with pytest.raises(UnresolvedIdError):
        index.lookup_rule("CAP-A-none#some-rule")


@pytest.mark.contract("CAP-DOCS-document-lookup#rule-refs", "CAP-DOCS-document-model#reference-queries")
def test_refs_in_lists_the_citations_of_one_rule(rules: Path) -> None:
    result = _docs("refs", "CAP-A-old#some-rule", "--direction", "in", workspace=rules)
    assert result.exit_code == 0
    assert result.stdout.splitlines() == [
        "[REF: UC-a path=docs/behavior/usecases/a/UC-a.md status=- fields=body count=2]",
        "[REF: UC-b path=docs/behavior/usecases/a/UC-b.md status=- fields=body count=1]",
        "[PAGE: total=2 offset=0 limit=20 count=2 next=-]",
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#rule-refs")
def test_refs_out_lists_the_references_inside_the_rule(rules: Path) -> None:
    result = _docs("refs", "CAP-A-x#some-rule", workspace=rules)
    assert result.exit_code == 0
    assert result.stdout.splitlines() == [
        "[REF: UC-c path=docs/behavior/usecases/a/UC-c.md status=active fields=body count=2]",
        "[PAGE: total=1 offset=0 limit=20 count=1 next=-]",
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#rule-refs")
def test_refs_pages_with_the_canonical_rule_id(rules: Path) -> None:
    result = _docs("refs", "CAP-A-old#some-rule", "--direction", "in", "--limit", "1", workspace=rules)
    assert result.stdout.splitlines()[-1] == (
        f"[NEXT_CMD: uv run devkit docs refs 'CAP-A-x#some-rule' --direction in -w {rules} --limit 1 --offset 1]"
    )


def test_refs_json_names_the_rule_and_every_reference_carries_its_fragment(rules: Path) -> None:
    payload = json.loads(
        _docs("refs", "CAP-A-x#some-rule", "--direction", "in", "--format", "json", workspace=rules).stdout
    )
    assert payload["id"] == "CAP-A-x#some-rule"
    references = [ref for item in payload["items"] for ref in item["references"]]
    assert {ref["rule"] for ref in references} == {"some-rule"}
    assert {ref["target"] for ref in references} == {"CAP-A-x", "CAP-A-old"}


@pytest.mark.contract("CAP-DOCS-document-model#reference-queries")
def test_document_refs_count_rule_citations(rules: Path) -> None:
    result = _docs("refs", "CAP-A-x", "--direction", "in", workspace=rules)
    assert result.stdout.splitlines()[:2] == [
        "[REF: UC-a path=docs/behavior/usecases/a/UC-a.md status=- fields=body count=3]",
        "[REF: UC-b path=docs/behavior/usecases/a/UC-b.md status=- fields=body count=1]",
    ]
    document_json = json.loads(_docs("refs", "UC-c", "--direction", "in", "--format", "json", workspace=rules).stdout)
    assert {ref["rule"] for item in document_json["items"] for ref in item["references"]} == {None}


@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes", "CAP-DOCS-document-lookup#rule-refs")
def test_refs_in_never_lists_a_marker_and_has_no_marker_key(workspace: Path, write: Write) -> None:
    """``SPEC-decouple-planned-rule-markers`` AC-02: a legacy marker's work ID yields no reference."""
    write("docs/work/proposals/PROP-x/proposal.md", _doc("PROP-x", status="accepted"))
    write(CAP, _doc("CAP-A-x", "1. **Some Rule**: [planned: PROP-x] text\n2. **Other**: cites `PROP-x`\n"))
    payload = json.loads(_docs("refs", "PROP-x", "--direction", "in", "--format", "json", workspace=workspace).stdout)
    references = [ref for item in payload["items"] for ref in item["references"]]
    assert [ref["line"] for ref in references] == [5]
    assert all("marker" not in ref for ref in references)


@pytest.mark.contract("CAP-DOCS-document-model#computed-on-every-parse")
def test_a_renamed_rule_gets_its_new_id_and_nothing_stores_rule_ids(workspace: Path, write: Write) -> None:
    path = "docs/behavior/capabilities/a/CAP-A-z.md"
    write(path, _doc("CAP-A-z", "# [CAP-A-z] Z\n\n1. **Old Name**: text\n", status="active"))
    assert _docs("resolve", "CAP-A-z#old-name", workspace=workspace).exit_code == 0
    write(path, _doc("CAP-A-z", "# [CAP-A-z] Z\n\n1. **New Name**: text\n", status="active"))
    renamed = _docs("resolve", "CAP-A-z#new-name", "--format", "json", workspace=workspace)
    assert renamed.exit_code == 0, renamed.output
    assert [rule["id"] for rule in json.loads(renamed.stdout)["rules"]] == ["CAP-A-z#new-name"]
    stale = _docs("resolve", "CAP-A-z#old-name", "--format", "json", workspace=workspace)
    assert stale.exit_code == 2
    assert [error["code"] for error in json.loads(stale.stdout)["errors"]] == ["DOCS_RULE_UNRESOLVED"]
    # No anchor, frontmatter field or generated file holds a derived rule ID.
    for file in workspace.rglob("*"):
        if file.is_file():
            text = file.read_text(encoding="utf-8", errors="replace")
            assert "old-name" not in text and "new-name" not in text, file


@pytest.mark.contract("CAP-DOCS-document-model#explicit-rule-id", "CAP-DOCS-document-model#rule-resolution")
def test_a_rule_with_an_explicit_id_resolves_and_lists_its_citations_by_that_id(workspace: Path, write: Write) -> None:
    body = "1. **장비 강화** {#equipment-upgrade}: [planned] cites `UC-c`.\n2. **보상**: no ID.\n"
    write("docs/behavior/capabilities/a/CAP-A-k.md", _doc("CAP-A-k", body, status="active"))
    write("docs/behavior/usecases/a/UC-a.md", _doc("UC-a", "`CAP-A-k#equipment-upgrade`\n"))
    write("docs/behavior/usecases/a/UC-c.md", _doc("UC-c", status="active"))
    index = DocumentIndex.load(workspace)
    document, rule, alias = index.lookup_rule("CAP-A-k#equipment-upgrade")
    assert (document.id, rule.name, rule.slug, rule.marker, alias) == (
        "CAP-A-k",
        "장비 강화",
        "equipment-upgrade",
        "planned",
        None,
    )
    assert list(index.rule_incoming(document, rule.slug)) == ["UC-a"]
    with pytest.raises(UnresolvedRuleError):
        index.lookup_rule("CAP-A-k#장비-강화")
    result = _docs("resolve", "CAP-A-k#equipment-upgrade", workspace=workspace)
    assert result.exit_code == 0, result.output
    assert result.stdout.startswith("[CAP_RULE: CAP-A-k#equipment-upgrade document=CAP-A-k ")
